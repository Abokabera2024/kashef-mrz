"""الطبقة 1: شكل السطرين (الطول، الحروف المسموحة، نوع الوثيقة)."""
import re
from . import result

BAD = re.compile(r"[^A-Z0-9<]")


def run(l1, l2):
    out = []
    for n, s in ((1, l1), (2, l2)):
        if len(s) == 44:
            out.append(result(f"FMT_LEN_{n}", "pass", "critical", f"line{n}",
                              f"طول السطر {n} صحيح (44 حرف)", "44", "44", []))
        else:
            out.append(result(f"FMT_LEN_{n}", "fail", "critical", f"line{n}",
                              f"طول السطر {n} غلط: لازم 44 حرف", "44", str(len(s)), [[n, 0, 44]]))
        bad = [(m.start(), m.group()) for m in BAD.finditer(s)]
        if bad:
            out.append(result(f"FMT_CHARS_{n}", "fail", "high", f"line{n}",
                              f"في السطر {n} حروف مش مسموحة في الـ MRZ (المسموح A-Z و0-9 و<)",
                              "A-Z 0-9 <", "".join(c for _, c in bad)[:10],
                              [[n, p, p + 1] for p, _ in bad if p < 44]))
        else:
            out.append(result(f"FMT_CHARS_{n}", "pass", "high", f"line{n}",
                              f"حروف السطر {n} كلها مسموحة", positions=[]))
    if l1[:1] == "P":
        out.append(result("FMT_DOCTYPE", "pass", "high", "doc_type", "نوع الوثيقة جواز سفر (P)", "P", "P"))
    else:
        out.append(result("FMT_DOCTYPE", "fail", "high", "doc_type",
                          "السطر الأول لازم يبدأ بـ P (جواز سفر)", "P", l1[:1] or "—"))
    return out
