"""درجة الاشتباه والتقرير النهائي."""
import json
from datetime import date
from pathlib import Path

from . import parser, cleanup
from .validators import run_all
from .validators.logic import parse_date, COUNTRIES

CFG = json.loads((Path(__file__).resolve().parents[1] / "data" / "scoring.json").read_text())

LEVEL_AR = {"clean": "سليم", "notice": "تنبيه", "suspicious": "مشبوه", "high": "عالي الاشتباه"}


def score(checks):
    s = 0
    for c in checks:
        if c["status"] in ("fail", "warn"):
            s += CFG["weights"][c["severity"]]
        elif c["status"] == "read_error":
            s += CFG["read_error_weight"]
    s = min(100, s)
    level = next(name for limit, name in CFG["levels"] if s < limit)
    return s, level


def _mark_read_errors(checks, low_conf):
    """لو الفحص فشل عند حرف القراءة فيه ضعيفة، يبقى غالباً خطأ قراءة مش تزوير."""
    # الحروف اللي معاها «الحروف اللي اتشافت» بيحكم عليها _try_repair بس (أدق)
    weak = {(int(x[0]), int(x[1])) for x in low_conf if len(x) < 3}
    for c in checks:
        if c["status"] != "fail":
            continue
        hit = any((ln, i) in weak for ln, a, b in c["positions"] for i in range(a, b))
        if hit:
            c["status"] = "read_error"
            c["message"] += " — غالباً خطأ في قراءة الصورة، راجع الحرف ده"


def _try_repair(raw1, raw2, checks, today, low_confidence=None):
    """من الصورة بس: لو تبديل حرف بشبيهه بيخلّي الفحوصات تعدّي، نعتبرها غلطة قراءة
    (مش تزوير) ونقول للمستخدم يراجع الحرف ده. مابنصلّحش من ورا ضهره."""
    # الحرف لازم يكون ضعيف، ولو القراءة قالت الحروف اللي شافتها، البديل لازم يكون منهم
    weak = None
    if low_confidence is not None:
        weak = {(int(x[0]), int(x[1])): (str(x[2]) if len(x) > 2 and x[2] is not None else None) for x in low_confidence}

    def allowed(r):
        if weak is None:
            return True
        key = (r[0], r[1])
        return key in weak and (weak[key] is None or r[2] in weak[key])

    repairs = [r for c in checks if c["status"] == "fail"
               for r in [x for x in c.get("repair", []) if allowed(x)][:1]]
    if not repairs:
        return
    l = [list(parser.fit(raw1)), list(parser.fit(raw2))]
    for ln, pos, alt in repairs:
        l[ln - 1][pos] = alt
    r1, r2 = "".join(l[0]), "".join(l[1])
    again = {c["id"]: c["status"] for c in run_all(r1, r2, parser.parse(r1, r2), today)}
    for c in checks:
        if c["status"] == "fail" and again.get(c["id"]) == "pass":
            c["status"] = "read_error"
            c["message"] += " — غالباً خطأ في قراءة الصورة؛ راجع الحرف المقترح"


def check(line1: str, line2: str, source: str = "text", low_confidence=None, today=None) -> dict:
    today = today or date.today()
    raw1, raw2 = parser.normalize(line1), parser.normalize(line2)
    fixes = []
    if source == "image":
        (f1, f2), fixes = cleanup.clean((parser.fit(raw1), parser.fit(raw2)))
        if len(raw1) == 44:
            raw1 = f1
        if len(raw2) == 44:
            raw2 = f2
    p = parser.parse(raw1, raw2)
    checks = run_all(raw1, raw2, p, today)
    if low_confidence:
        _mark_read_errors(checks, low_confidence)
    if source == "image":
        _try_repair(raw1, raw2, checks, today, low_confidence)
    s, level = score(checks)

    dob, _ = parse_date(p["dob"], "dob", today)
    exp, _ = parse_date(p["expiry"], "expiry", today)
    nat = p["nationality"].replace("<", "")
    fields = {
        "surname": p["surname"],
        "given_names": p["given_names"],
        "passport_no": p["passport_no"].rstrip("<"),
        "nationality": nat,
        "nationality_ar": COUNTRIES["arabic"].get(nat, ""),
        "issuer": p["issuer"].replace("<", ""),
        "dob": dob.isoformat() if dob else p["dob"],
        "sex": {"M": "ذكر", "F": "أنثى", "<": "غير محدد"}.get(p["sex"], p["sex"]),
        "expiry": exp.isoformat() if exp else p["expiry"],
        "personal_no": p["personal_no"].rstrip("<"),
    }
    fails = [c for c in checks if c["status"] == "fail"]
    warns = [c for c in checks if c["status"] == "warn"]
    reads = [c for c in checks if c["status"] == "read_error"]
    if not fails and not reads:
        summary = "كل الفحوصات عدّت." + (f" فيه {len(warns)} ملاحظة بسيطة." if warns else "")
    else:
        parts = ([f"{len(fails)} فحص فشل"] if fails else []) + ([f"{len(reads)} غالباً خطأ قراءة (راجع الحروف الملوّنة)"] if reads else [])
        summary = "فيه " + " و".join(parts) + ": " + "، ".join(c["message"].split(" — ")[0] for c in (fails + reads)[:3])
    return {
        "level": level,
        "level_ar": LEVEL_AR[level],
        "risk_score": s,
        "summary": summary,
        "lines": list(p["lines"]),
        "input_lengths": [len(raw1), len(raw2)],
        "fields": fields,
        "checks": checks,
        "ocr_fixes": fixes,
        "counts": {"pass": sum(c["status"] == "pass" for c in checks), "fail": len(fails),
                   "warn": len(warns), "read_error": len(reads), "total": len(checks)},
        "disclaimer": "النتيجة مؤشر اشتباه مبني على فحص الـ MRZ، مش حكم قانوني نهائي.",
    }
