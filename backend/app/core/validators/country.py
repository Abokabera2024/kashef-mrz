"""الطبقة 4: قواعد كل دولة (من ملف JSON)."""
import json
import re
from pathlib import Path
from . import result

RULES = json.loads((Path(__file__).resolve().parents[2] / "data" / "country_rules.json").read_text(encoding="utf-8"))


def run(p):
    code = p["issuer"].replace("<", "")
    rule = RULES.get(code)
    if not rule:
        return []
    num = p["passport_no"].rstrip("<")
    if re.fullmatch(rule["passport_no"], num):
        return [result("CT_PASSPORT_FMT", "pass", "medium", "passport_no",
                       f"رقم الجواز مطابق لشكل جوازات {code} ({rule['note']})", found=num)]
    return [result("CT_PASSPORT_FMT", "fail", "medium", "passport_no",
                   f"رقم الجواز مش مطابق لشكل جوازات {code} ({rule['note']})", rule["note"], num)]
