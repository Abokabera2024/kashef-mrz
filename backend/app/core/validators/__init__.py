"""كل فحص بيرجع نتيجة موحدة:
{id, status: pass|fail|warn|read_error, severity, field, message, expected, found, positions}
positions = [[السطر, البداية, النهاية]] علشان الواجهة تلوّن الحرف المشبوه.
"""
from ..parser import FIELDS


def result(id, status, severity, field, message, expected=None, found=None, positions=None):
    if positions is None:
        positions = []
        for f in field.split(","):
            if f in FIELDS:
                ln, a, b = FIELDS[f]
                positions.append([ln, a, b])
    return {
        "id": id, "status": status, "severity": severity, "field": field,
        "message": message, "expected": expected, "found": found, "positions": positions,
    }


from . import format as format_v, checks, logic, country  # noqa: E402


def run_all(raw1, raw2, parsed, today=None):
    out = []
    out += format_v.run(raw1, raw2)
    out += checks.run(parsed)
    out += logic.run(parsed, today)
    out += country.run(parsed)
    return out
