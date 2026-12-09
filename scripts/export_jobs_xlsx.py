#!/usr/bin/env python3
"""把阶段 3 的评估结果导出成 Excel 岗位清单。

用法：
    python scripts/export_jobs_xlsx.py input.json
    python scripts/export_jobs_xlsx.py input.json --output "C:/Users/x/Desktop/实习岗位清单-2026-12-09.xlsx"
    python scripts/export_jobs_xlsx.py input.json --no-merge

输入 JSON 结构见 references/evaluate.md。默认输出到桌面
`实习岗位清单-YYYY-MM-DD.xlsx`；同名文件已存在时按“公司 + 岗位”合并，
不会丢掉之前评估过的岗位，并保留已填的投递状态、投递日期、下一步和净收入估算。
工作表包括“岗位清单”“快速筛选”“已排除”“检索说明”，有公司核验数据时增加
“公司核验”。
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date
from pathlib import Path

try:
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
except ImportError:  # pragma: no cover
    sys.exit("缺少 openpyxl：先运行 pip install openpyxl，再重试。")


HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(bold=True, size=11, color="FFFFFF")
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
HEADER_BORDER = Border(bottom=Side(style="thin", color="BFBFBF"))
BODY_ALIGN = Alignment(vertical="top", wrap_text=True)
CENTER_ALIGN = Alignment(horizontal="center", vertical="top", wrap_text=True)
LINK_FONT = Font(color="0563C1", underline="single")

JOB_COLUMNS = [
    ("序号", 6, "index"),
    ("城市", 8, "city"),
    ("公司", 24, "company"),
    ("岗位", 26, "role"),
    ("工作地点", 24, "location"),
    ("薪资", 16, "salary"),
    ("用工类型", 14, "employment_type"),
    ("届别要求", 16, "eligibility"),
    ("总分", 7, "score"),
    ("结论", 9, "verdict"),
    ("技术匹配", 9, "tech"),
    ("经验匹配", 9, "experience"),
    ("领域匹配", 9, "domain"),
    ("沟通匹配", 9, "communication"),
    ("薪酬/地点", 10, "comp_location"),
    ("成长性", 8, "growth"),
    ("亮点 / 匹配点", 46, "highlights"),
    ("风险 / 待确认", 42, "risks"),
    ("来源", 10, "source"),
    ("链接", 42, "link"),
    ("投递状态", 10, "status"),
    ("投递日期", 12, "applied_date"),
    ("下一步", 28, "next_step"),
    ("月净收入估算", 16, "monthly_net"),
]

SCREENED_COLUMNS = [
    ("公司", 24, "company"),
    ("岗位", 26, "role"),
    ("城市", 8, "city"),
    ("工作地点", 20, "location"),
    ("初筛结论", 10, "conclusion"),
    ("关键依据", 40, "reason"),
    ("缺失信息", 30, "missing"),
    ("来源", 10, "source"),
    ("链接", 42, "link"),
]

EXCLUDED_COLUMNS = [
    ("公司", 30, "company"),
    ("岗位", 32, "role"),
    ("城市", 18, "city"),
    ("排除原因", 56, "reason"),
]

SOURCE_COLUMNS = [
    ("站点", 18, "site"),
    ("状态", 12, "status"),
    ("说明", 80, "note"),
]

COMPANY_COLUMNS = [
    ("公司", 26, "company"),
    ("统一社会信用代码", 22, "credit_code"),
    ("成立日期", 12, "founded"),
    ("注册资本", 14, "registered_capital"),
    ("员工人数", 14, "employees"),
    ("企业规模", 10, "scale"),
    ("登记状态", 12, "status"),
    ("企查分", 8, "score_qcc"),
    ("自身风险", 10, "risks"),
    ("司法案件", 10, "lawsuits"),
    ("经营异常", 10, "abnormal"),
    ("劳动仲裁", 10, "labor_arbitration"),
    ("核验结论", 34, "verdict"),
    ("企查查链接", 42, "link"),
]

CENTER_KEYS = {"index", "score", "tech", "experience", "domain", "communication",
               "comp_location", "growth", "verdict", "status", "applied_date",
               "monthly_net"}


def verdict_for(score: float) -> str:
    if score >= 80:
        return "值得投"
    if score >= 65:
        return "可以投"
    if score >= 50:
        return "谨慎"
    return "不建议"


def as_int(value, default=None):
    if value is None or value == "":
        return default
    try:
        return int(round(float(value)))
    except (TypeError, ValueError):
        return default


def text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "；".join(str(v) for v in value)
    return str(value).strip()


def flatten_job(job: dict) -> dict:
    scores = job.get("scores") or {}
    score = as_int(job.get("score") or job.get("total"))
    row = {
        "city": text(job.get("city")),
        "company": text(job.get("company")),
        "role": text(job.get("role") or job.get("title")),
        "location": text(job.get("location")),
        "salary": text(job.get("salary")),
        "employment_type": text(job.get("employment_type")),
        "eligibility": text(job.get("eligibility")),
        "score": score,
        "verdict": text(job.get("verdict")) or (verdict_for(score) if score is not None else ""),
        "tech": as_int(job.get("tech", scores.get("tech"))),
        "experience": as_int(job.get("experience", scores.get("experience"))),
        "domain": as_int(job.get("domain", scores.get("domain"))),
        "communication": as_int(job.get("communication", scores.get("communication"))),
        "comp_location": as_int(job.get("comp_location", scores.get("comp_location"))),
        "growth": as_int(job.get("growth", scores.get("growth"))),
        "highlights": text(job.get("highlights")),
        "risks": text(job.get("risks")),
        "source": text(job.get("source")),
        "link": text(job.get("link") or job.get("url") or job.get("source_url")),
        "status": text(job.get("status")),
        "applied_date": text(job.get("applied_date")),
        "next_step": text(job.get("next_step")),
        "monthly_net": text(job.get("monthly_net")),
    }
    return row


def display_width(value: str) -> int:
    return sum(2 if ord(ch) > 0x2E7F else 1 for ch in value)


def row_height(row: dict, columns) -> float:
    lines = 1
    for _, width, key in columns:
        value = text(row.get(key))
        if not value:
            continue
        usable = max(width - 1, 4)
        need = math.ceil(display_width(value) / usable)
        lines = max(lines, need)
    return min(max(30, lines * 15), 180)


def write_sheet(ws, columns, rows, *, with_index: bool, center_keys: set[str]):
    for col, (title, width, _) in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=col, value=title)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = HEADER_ALIGN
        cell.border = HEADER_BORDER
        ws.column_dimensions[cell.column_letter].width = width
    ws.row_dimensions[1].height = 30

    for offset, row in enumerate(rows, start=2):
        for col, (_, _, key) in enumerate(columns, start=1):
            value = row.get(key)
            if key == "index" and with_index:
                value = offset - 1
            cell = ws.cell(row=offset, column=col, value=value)
            cell.alignment = CENTER_ALIGN if key in center_keys else BODY_ALIGN
            if key == "link" and isinstance(value, str) and value.startswith("http"):
                cell.hyperlink = value
                cell.font = LINK_FONT
        ws.row_dimensions[offset].height = row_height(row, columns)

    ws.freeze_panes = "A2"
    last_col = ws.cell(row=1, column=len(columns)).column_letter
    ws.auto_filter.ref = f"A1:{last_col}{max(len(rows) + 1, 1)}"


def read_existing(path: Path) -> dict:
    """读取旧文件，按表头还原成行字典。"""
    result = {"jobs": [], "screened": [], "excluded": [], "companies": [],
              "sources": []}
    try:
        wb = load_workbook(path)
    except Exception:
        return result

    specs = [
        ("jobs", "岗位清单", JOB_COLUMNS),
        ("screened", "快速筛选", SCREENED_COLUMNS),
        ("excluded", "已排除", EXCLUDED_COLUMNS),
        ("companies", "公司核验", COMPANY_COLUMNS),
        ("sources", "检索说明", SOURCE_COLUMNS),
    ]
    for bucket, title, columns in specs:
        if title not in wb.sheetnames:
            continue
        ws = wb[title]
        header = [text(c.value) for c in ws[1]]
        index_map = {}
        for key, (name, _, field) in zip(range(len(columns)), columns):
            if name in header:
                index_map[field] = header.index(name)
        for values in ws.iter_rows(min_row=2, values_only=True):
            if all(v is None or str(v).strip() == "" for v in values):
                continue
            row = {}
            for field, idx in index_map.items():
                if idx < len(values):
                    value = values[idx]
                    row[field] = value.strip() if isinstance(value, str) else value
            if any(text(v) for k, v in row.items() if k != "index"):
                result[bucket].append(row)
    return result


def merge_rows(existing, fresh, key_fields, carry_fields=()):
    fresh = [r for r in fresh if any(text(r.get(k)) for k in key_fields)]
    seen = {tuple(text(r.get(k)) for k in key_fields): r for r in fresh}
    old_map = {tuple(text(r.get(k)) for k in key_fields): r for r in existing}
    for key, row in seen.items():
        old = old_map.get(key)
        if not old:
            continue
        for field in carry_fields:
            if not text(row.get(field)) and text(old.get(field)):
                row[field] = old.get(field)
    kept = []
    for old in existing:
        key = tuple(text(old.get(k)) for k in key_fields)
        if key in seen or not any(key):
            continue
        kept.append(old)
    return fresh + kept


def sort_jobs(rows):
    return sorted(rows, key=lambda r: (as_int(r.get("score"), -1)), reverse=True)


def default_output(day: str) -> Path:
    home = Path.home()
    for candidate in (home / "Desktop", home / "OneDrive" / "Desktop", home / "桌面"):
        if candidate.is_dir():
            return candidate / f"实习岗位清单-{day}.xlsx"
    return Path.cwd() / f"实习岗位清单-{day}.xlsx"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="导出岗位清单 Excel")
    parser.add_argument("input", help="评估结果 JSON 文件")
    parser.add_argument("--output", help="输出 xlsx 路径；默认桌面 实习岗位清单-YYYY-MM-DD.xlsx")
    parser.add_argument("--no-merge", action="store_true", help="目标文件已存在时直接覆盖")
    args = parser.parse_args(argv)

    src = Path(args.input)
    if not src.is_file():
        sys.exit(f"找不到输入文件：{src}")
    with src.open(encoding="utf-8") as fh:
        payload = json.load(fh)

    day = text(payload.get("date")) or date.today().isoformat()
    out = Path(args.output) if args.output else default_output(day)
    out.parent.mkdir(parents=True, exist_ok=True)

    jobs = [flatten_job(j) for j in payload.get("jobs") or []]
    screened = [
        {
            "company": text(x.get("company")),
            "role": text(x.get("role") or x.get("title")),
            "city": text(x.get("city")),
            "location": text(x.get("location")),
            "conclusion": text(x.get("conclusion") or x.get("verdict")),
            "reason": text(x.get("reason")),
            "missing": text(x.get("missing")),
            "source": text(x.get("source")),
            "link": text(x.get("link") or x.get("url")),
        }
        for x in payload.get("screened") or []
    ]
    excluded = [
        {
            "company": text(x.get("company")),
            "role": text(x.get("role") or x.get("title")),
            "city": text(x.get("city")),
            "reason": text(x.get("reason")),
        }
        for x in payload.get("excluded") or []
    ]
    companies = [
        {
            "company": text(x.get("company")),
            "credit_code": text(x.get("credit_code")),
            "founded": text(x.get("founded")),
            "registered_capital": text(x.get("registered_capital")),
            "employees": text(x.get("employees")),
            "scale": text(x.get("scale")),
            "status": text(x.get("status")),
            "score_qcc": as_int(x.get("score_qcc")),
            "risks": text(x.get("risks")),
            "lawsuits": text(x.get("lawsuits")),
            "abnormal": text(x.get("abnormal")),
            "labor_arbitration": text(x.get("labor_arbitration")),
            "verdict": text(x.get("verdict")),
            "link": text(x.get("link") or x.get("url")),
        }
        for x in payload.get("companies") or []
    ]
    sources = [
        {
            "site": text(x.get("site")),
            "status": text(x.get("status")),
            "note": text(x.get("note") or x.get("description")),
        }
        for x in payload.get("sources") or []
    ]

    if out.exists() and not args.no_merge:
        old = read_existing(out)
        jobs = merge_rows(
            old["jobs"], jobs, ("company", "role"),
            carry_fields=("status", "applied_date", "next_step", "monthly_net"),
        )
        screened = merge_rows(old["screened"], screened, ("company", "role"))
        excluded = merge_rows(old["excluded"], excluded, ("company", "role"))
        companies = merge_rows(old["companies"], companies, ("company",))
        sources = merge_rows(old["sources"], sources, ("site",))

    for row in jobs:
        if not text(row.get("status")):
            row["status"] = "未投"

    jobs = sort_jobs(jobs)
    for i, row in enumerate(jobs, start=1):
        row["index"] = i

    wb = Workbook()
    ws_jobs = wb.active
    ws_jobs.title = "岗位清单"
    write_sheet(ws_jobs, JOB_COLUMNS, jobs, with_index=True, center_keys=CENTER_KEYS)
    write_sheet(wb.create_sheet("快速筛选"), SCREENED_COLUMNS, screened,
                with_index=False, center_keys={"conclusion"})
    write_sheet(wb.create_sheet("已排除"), EXCLUDED_COLUMNS, excluded,
                with_index=False, center_keys=set())
    if companies:
        write_sheet(wb.create_sheet("公司核验"), COMPANY_COLUMNS, companies,
                    with_index=False, center_keys=set())
    write_sheet(wb.create_sheet("检索说明"), SOURCE_COLUMNS, sources,
                with_index=False, center_keys=set())

    wb.save(out)
    print(f"已生成：{out}")
    print(f"岗位 {len(jobs)} 个，快速筛选 {len(screened)} 个，已排除 {len(excluded)} 个，"
          f"公司核验 {len(companies)} 个，检索说明 {len(sources)} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
