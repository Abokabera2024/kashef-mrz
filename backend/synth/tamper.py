"""أنواع تلاعب مسمّاة لاختبار حدود الفحص. كل عينة بتتسجل بنوعها وموضعها."""
import random

from app.core.checkdigits import compute

TYPES = {
    "name_char": "تغيير حرف في الاسم",
    "dob_digit": "تغيير رقم في تاريخ الميلاد",
    "expiry_digit": "تغيير رقم في تاريخ الانتهاء (تمديد الصلاحية)",
    "passport_digit": "تغيير رقم في رقم الجواز",
    "nationality": "تغيير الجنسية",
    "check_digit_only": "تغيير رقم تحقق بس",
    "recompute": "تغيير تاريخ الميلاد مع إعادة حساب كل أرقام التحقق (تزوير محترف)",
}


def _swap(s, i, new):
    return s[:i] + new + s[i + 1:]


def _other_digit(rng, d):
    return rng.choice([x for x in "0123456789" if x != d])


def _recompute(l2):
    l2 = _swap(l2, 9, compute(l2[0:9]))
    l2 = _swap(l2, 19, compute(l2[13:19]))
    l2 = _swap(l2, 27, compute(l2[21:27]))
    if l2[28:42] != "<" * 14:
        l2 = _swap(l2, 42, compute(l2[28:42]))
    return _swap(l2, 43, compute(l2[0:10] + l2[13:20] + l2[21:43]))


def tamper(l1, l2, kind, rng=None):
    rng = rng or random.Random()
    if kind == "name_char":
        idx = [i for i in range(5, 44) if l1[i] != "<"]
        i = rng.choice(idx)
        l1 = _swap(l1, i, rng.choice([c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c != l1[i]]))
        return l1, l2, (1, i)
    if kind == "nationality":
        cur = l2[10:13]
        new = rng.choice([c for c in ("EGY", "SAU", "SYR", "LBY", "IRQ", "YEM") if c != cur])
        return l1, l2[:10] + new + l2[13:], (2, 10)
    if kind == "check_digit_only":
        i = rng.choice([9, 19, 27, 43])
        return l1, _swap(l2, i, _other_digit(rng, l2[i])), (2, i)
    if kind == "passport_digit":
        i = rng.choice([i for i in range(0, 9) if l2[i] != "<"])
        new = _other_digit(rng, l2[i]) if l2[i].isdigit() else rng.choice([c for c in "ABCDEFGHJKLMNPRSTUVWXYZ" if c != l2[i]])
        return l1, _swap(l2, i, new), (2, i)
    if kind in ("dob_digit", "expiry_digit"):
        base = 13 if kind == "dob_digit" else 21
        i = base + rng.choice([0, 1, 5])  # سنة أو يوم
        return l1, _swap(l2, i, _other_digit(rng, l2[i])), (2, i)
    if kind == "recompute":
        i = 13 + 1  # الرقم التاني في السنة
        l2 = _swap(l2, i, _other_digit(rng, l2[i]))
        return l1, _recompute(l2), (2, i)
    raise ValueError(kind)
