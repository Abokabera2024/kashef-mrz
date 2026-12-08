"""الطبقة 2: أرقام التحقق الخمسة."""
from . import result
from ..checkdigits import compute, composite_source
from ..cleanup import CONFUSIONS
from ..parser import FIELDS

LABELS = {
    "passport_no": "رقم الجواز",
    "dob": "تاريخ الميلاد",
    "expiry": "تاريخ الانتهاء",
    "personal_no": "الرقم الشخصي",
}


def _suggest(parsed, data_field, cd_field):
    """جرّب تبديل حرف واحد بشبيهه؛ لو صلّح الحسبة يبقى غالباً غلطة قراءة أو كتابة."""
    data, cd = parsed[data_field], parsed[cd_field]
    ln, start, _ = FIELDS[data_field]
    cd_pos = FIELDS[cd_field][1]
    fixes, raw = [], []
    for i, c in enumerate(data):
        for alt in CONFUSIONS.get(c, ""):
            cand = data[:i] + alt + data[i + 1:]
            if compute(cand) == cd:
                fixes.append(f"«{c}» في الخانة {start + i + 1} يمكن تكون «{alt}»")
                raw.append([ln, start + i, alt])
    for alt in CONFUSIONS.get(cd, ""):  # يمكن رقم التحقق نفسه هو اللي اتقري غلط
        if compute(data) == alt:
            fixes.append(f"رقم التحقق «{cd}» يمكن يكون «{alt}»")
            raw.append([ln, cd_pos, alt])
    return fixes[:3], raw


def run(p):
    out = []
    cd_map = {"passport_no": "passport_cd", "dob": "dob_cd", "expiry": "expiry_cd", "personal_no": "personal_cd"}
    for f, label in LABELS.items():
        cd_f = cd_map[f]
        data, cd = p[f], p[cd_f]
        exp = compute(data)
        ok = cd == exp
        # الرقم الشخصي الفاضي مسموح يبقى رقم تحققه < أو 0
        if f == "personal_no" and set(data) == {"<"} and cd in "<0":
            ok = True
        cid = "CD_" + f.upper().replace("_NO", "")
        if ok:
            out.append(result(cid, "pass", "high", f"{f},{cd_f}",
                              f"رقم التحقق بتاع {label} صحيح", exp, cd))
        else:
            r = result(cid, "fail", "high", f"{f},{cd_f}",
                       f"رقم التحقق بتاع {label} غلط", exp, cd)
            r["suggestions"], r["repair"] = _suggest(p, f, cd_f)
            out.append(r)
    line2 = p["lines"][1]
    exp = compute(composite_source(line2))
    found = p["composite_cd"]
    pos = [[2, 0, 10], [2, 13, 20], [2, 21, 44]]
    if exp == found:
        out.append(result("CD_COMPOSITE", "pass", "high", "composite_cd",
                          "رقم التحقق النهائي (المجمّع) صحيح", exp, found, pos))
    else:
        out.append(result("CD_COMPOSITE", "fail", "high", "composite_cd",
                          "رقم التحقق النهائي (المجمّع) غلط — في حاجة اتغيّرت في السطر التاني",
                          exp, found, pos))
    return out
