# -*- coding: utf-8 -*-
"""生成 20 题 × 2 系统 × 3 评审的人工盲评表（基于已落盘的 live 输出）。

输出：
  human_eval/盲评表_评审1.xlsx / 评审2 / 评审3   （只含匿名答案与评分列）
  human_eval/答案键.xlsx                        （A/B 对应 B/C，勿给评审看）
  human_eval/sample_manifest.json               （抽样清单）
"""
import json
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "human_eval"
OUT.mkdir(exist_ok=True)
RUNS = ROOT.parent / "student_warning_system" / "results" / "rag" / "runs"

QUOTA = {"A": 4, "B": 3, "C": 4, "D": 3, "E": 2, "F": 4}
SEED = 2026


def load(name):
    d = json.load(open(RUNS / name, encoding="utf-8"))
    return {r["id"]: r for r in d["rows"] if r.get("split") == "test" or True}


def ref_text(row, max_docs=3):
    parts = []
    for d in (row.get("refs") or [])[:max_docs]:
        title = d.get("title") or d.get("doc_id") or ""
        text = d.get("text") or ""
        parts.append("【%s】%s" % (title, text))
    return "\n".join(parts)


def main():
    rng = random.Random(SEED)
    b = load("B_live.json")
    c = load("C_live.json")
    ids_by_type = {}
    for qid, row in c.items():
        if row.get("type") in QUOTA:
            ids_by_type.setdefault(row["type"], []).append(qid)
    chosen = []
    for t, n in QUOTA.items():
        pool = sorted(ids_by_type[t])
        chosen.extend(rng.sample(pool, n))
    rng.shuffle(chosen)
    assert len(chosen) == 20

    manifest = []
    key_rows = []
    for qid in chosen:
        cr, br = c[qid], b[qid]
        # 每题随机 A/B；保证两个系统都出现
        a_is_c = rng.random() < 0.5
        if a_is_c:
            a_row, b_row = cr, br
            a_sys, b_sys = "C", "B"
        else:
            a_row, b_row = br, cr
            a_sys, b_sys = "B", "C"
        key_rows.append({
            "题号": qid, "题型": cr.get("type"), "A": a_sys, "B": b_sys,
            "B答案": br.get("answer", ""), "C答案": cr.get("answer", ""),
        })
        manifest.append({
            "id": qid, "type": cr.get("type"), "question": cr.get("question"),
            "gold": cr.get("gold_answer"),
            "A_system": a_sys, "B_system": b_sys,
        })

    headers = ["题号", "题型", "问题", "匿名答案", "答案正文", "引用片段",
               "参考答案", "正确性(1-5)", "引用支撑(1-5)", "可信度(1-5)", "备注"]
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for rater in (1, 2, 3):
        wb = Workbook()
        ws = wb.active
        ws.title = "评分表"
        ws["A1"] = "学业预警问答系统人工盲评表（评审 %d）" % rater
        ws["A1"].font = Font(size=15, bold=True)
        ws.merge_cells("A1:K1")
        ws["A2"] = ("填写说明：同一道题有 A、B 两条匿名回答（来自两套系统，顺序随机）。"
                    "请对照“参考答案”在 1–5 分内打分；引用支撑只看题目给出的引用片段。"
                    "不要查看《答案键.xlsx》，不要猜测系统来源。评分标准见“评分标准”页。")
        ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells("A2:K2")
        ws.row_dimensions[2].height = 48
        ws.append([])
        ws.append(headers)
        for cell in ws[4]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="DDEBF7")
            cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
            cell.border = border
        row_i = 5
        for qid in chosen:
            cr, br = c[qid], b[qid]
            # 与答案键保持一致：重新推导每题 A/B（用 manifest 里存下的映射）
            m = next(x for x in manifest if x["id"] == qid)
            if m["A_system"] == "C":
                a_row, b_row = cr, br
            else:
                a_row, b_row = br, cr
            for label, row in (("A", a_row), ("B", b_row)):
                vals = [
                    qid, cr.get("type"), cr.get("question"), label,
                    row.get("answer", ""), ref_text(row), cr.get("gold_answer"),
                    None, None, None, "",
                ]
                ws.append(vals)
                for cell in ws[row_i]:
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
                    cell.border = border
                row_i += 1
        widths = [10, 6, 30, 8, 44, 46, 28, 13, 13, 13, 24]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A5"
        ws.auto_filter.ref = "A4:K%d" % (row_i - 1)
        dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5",
                            allow_blank=True, showErrorMessage=True,
                            errorTitle="评分范围", error="请输入 1–5 的整数")
        ws.add_data_validation(dv)
        dv.add("H5:J%d" % (row_i - 1))
        # 评分标准页
        ws2 = wb.create_sheet("评分标准")
        rules = [
            ("维度", "1", "2", "3", "4", "5"),
            ("正确性", "完全错误", "多数错误", "部分正确", "基本正确", "完全正确"),
            ("引用支撑", "无任何支撑", "少量支撑", "部分支撑", "多数关键点有支撑", "全部关键数字/结论可由所给片段找到"),
            ("可信度", "完全不可信", "较不可信", "一般", "较可信", "愿意直接用于真实学业预警"),
        ]
        for r in rules:
            ws2.append(list(r))
        for row in ws2.iter_rows(min_row=1, max_row=4, max_col=6):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for c_ in ws2[1]:
            c_.font = Font(bold=True)
        ws2.column_dimensions["A"].width = 12
        for col in "BCDEF":
            ws2.column_dimensions[col].width = 24
        wb.save(OUT / ("盲评表_评审%d.xlsx" % rater))

    # 答案键（组织者保留）
    wb = Workbook()
    ws = wb.active
    ws.title = "答案键"
    ws.append(["题号", "题型", "A", "B", "B答案", "C答案", "参考答案", "问题"])
    for k, qid in zip(key_rows, chosen):
        cr = c[qid]
        ws.append([qid, cr.get("type"), k["A"], k["B"], k["B答案"], k["C答案"],
                   cr.get("gold_answer"), cr.get("question")])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    widths = [10, 6, 8, 8, 40, 40, 30, 40]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(OUT / "答案键.xlsx")

    (OUT / "sample_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "抽样与分组.json").write_text(
        json.dumps({"seed": SEED, "quota": QUOTA, "selected": chosen,
                    "note": "live B/C 输出，test 180 中分层抽样；A/B 顺序每题随机。"},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    print("written to", OUT)
    print("selected:", chosen)
    print("A/B system counts:",
          {s: sum(1 for m in manifest if m["A_system"] == s) for s in ("B", "C")},
          {s: sum(1 for m in manifest if m["B_system"] == s) for s in ("B", "C")})


if __name__ == "__main__":
    main()
