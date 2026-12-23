from __future__ import annotations
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

GOLD = Path("eval/golden.jsonl")
ANSWERS = Path("eval/reports/answers.jsonl")
REPORT = Path("eval/reports/answer_check.json")
REFUSAL_WORDS = ("无法确认", "未收录", "没有找到", "无法回答", "查无", "不能确认")

_D = re.compile(r"(\d{4})\s*[-/年]\s*(\d{1,2})\s*[-/月]\s*(\d{1,2})(?:\s*日)?")
_MD = re.compile(r"(?<!\d)(\d{1,2})\s*月\s*(\d{1,2})\s*日")
_NUM = re.compile(r"\d+(?:\.\d+)?")
_CITE = re.compile(r"\[(\d+)\]")


def _norm(s: str) -> str:
    s = s.replace(",", "").replace("，", "")
    s = _D.sub(lambda m: f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}", s)
    s = _MD.sub(lambda m: f"{int(m.group(1)):02d}-{int(m.group(2)):02d}", s)
    return re.sub(r"\s*[:：]\s*", ":", s)


def missing_numbers(answer: str, gold: str) -> list[str]:
    """gold 里出现的数字（含日期）是否都能在答案中找到，返回缺失的 token。"""
    a = _norm(answer)
    return [t for t in _NUM.findall(_norm(gold)) if t not in a]


def _is_refusal(text: str, refused: bool) -> bool:
    return refused or any(w in text for w in REFUSAL_WORDS)


def check_answer(row: dict, ans: dict) -> dict:
    text = ans.get("answer") or ""
    refused = _is_refusal(text, bool(ans.get("refused")))
    cites = ans.get("citations") or []
    problems: list[str] = []

    if row["type"] == "no_answer":
        if not refused:
            problems.append("该拒答却作答")
    else:
        if refused:
            problems.append("该作答却拒答")
        miss = missing_numbers(text, row.get("gold_answer") or "")
        if miss:
            problems.append("答案缺数字:" + ",".join(miss))

    used = {int(x) for x in _CITE.findall(text)}
    if not refused and cites:
        if not used:
            problems.append("有引用对象但答案未标 [n]")
        elif any(n < 1 or n > len(cites) for n in used):
            problems.append("引用编号越界")
        gold_src = set(row.get("gold_sources") or [])
        if gold_src and not ({c.get("source") for c in cites} & gold_src):
            problems.append("引用来源不含标准来源")

    return {"id": row["id"], "type": row["type"], "ok": not problems, "problems": problems}


def _load(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def collect(out: Path = ANSWERS) -> int:
    """M8 之后可用：逐题跑服务层（每题独立 session），把答案落盘。"""
    from app.service import ask_once

    rows = _load(GOLD)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            res = ask_once(r["question"], session_id=f"eval-{r['id']}")
            rec = {"id": r["id"], "answer": res.get("answer", ""),
                   "refused": res.get("refused", False),
                   "citations": res.get("citations", [])}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return len(rows)


def main() -> None:
    if "--collect" in sys.argv:
        print(f"已跑 {collect()} 题 → {ANSWERS}")
    gold = {r["id"]: r for r in _load(GOLD)}
    ans = {r["id"]: r for r in _load(ANSWERS)}
    results = [check_answer(gold[i], ans[i]) for i in gold if i in ans]

    by_type: dict[str, list[bool]] = defaultdict(list)
    for r in results:
        by_type[r["type"]].append(r["ok"])
    report = {
        "n": len(results),
        "pass": sum(r["ok"] for r in results),
        "by_type": {t: {"n": len(v), "pass": sum(v), "fail": len(v) - sum(v)}
                    for t, v in by_type.items()},
        "failed": [r for r in results if not r["ok"]],
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
