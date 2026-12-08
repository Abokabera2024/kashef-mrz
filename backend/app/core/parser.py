"""تنظيف المدخل وتقسيم سطري جواز TD3 لحقول."""
import re

LINE_LEN = 44
ALLOWED = re.compile(r"[^A-Z0-9<]")

# (السطر، البداية، النهاية) — المواضع من 0
FIELDS = {
    "doc_type": (1, 0, 1),
    "subtype": (1, 1, 2),
    "issuer": (1, 2, 5),
    "name": (1, 5, 44),
    "passport_no": (2, 0, 9),
    "passport_cd": (2, 9, 10),
    "nationality": (2, 10, 13),
    "dob": (2, 13, 19),
    "dob_cd": (2, 19, 20),
    "sex": (2, 20, 21),
    "expiry": (2, 21, 27),
    "expiry_cd": (2, 27, 28),
    "personal_no": (2, 28, 42),
    "personal_cd": (2, 42, 43),
    "composite_cd": (2, 43, 44),
}

_LOOKALIKE_FILLERS = "‹«<＜〈"


def normalize(line: str) -> str:
    """حروف كبيرة، من غير مسافات، وأشكال علامة < المختلفة تبقى <."""
    s = (line or "").upper().strip()
    for ch in _LOOKALIKE_FILLERS:
        s = s.replace(ch, "<")
    return re.sub(r"\s+", "", s)


def fit(line: str) -> str:
    """نسخة طولها 44 بالظبط علشان التقسيم مايقعش (الفحص بيبلّغ عن الطول الأصلي)."""
    s = ALLOWED.sub("<", line)
    return (s + "<" * LINE_LEN)[:LINE_LEN]


def get(lines: tuple, field: str) -> str:
    ln, a, b = FIELDS[field]
    return lines[ln - 1][a:b]


def split_name(name_field: str):
    raw = name_field.rstrip("<")
    if "<<" in raw:
        sur, given = raw.split("<<", 1)
    else:
        sur, given = raw, ""
    clean = lambda x: re.sub(r"<+", " ", x).strip()
    return clean(sur), clean(given)


def parse(line1: str, line2: str) -> dict:
    l1, l2 = fit(line1), fit(line2)
    lines = (l1, l2)
    out = {k: get(lines, k) for k in FIELDS}
    out["surname"], out["given_names"] = split_name(out["name"])
    out["lines"] = lines
    return out
