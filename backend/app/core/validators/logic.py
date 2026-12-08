"""الطبقة 3: منطق البيانات (التواريخ، العمر، الجنس، الدولة، الاسم)."""
import json
import re
from datetime import date
from pathlib import Path
from . import result

DATA = Path(__file__).resolve().parents[2] / "data"
COUNTRIES = json.loads((DATA / "countries.json").read_text(encoding="utf-8"))
CODES = set(COUNTRIES["codes"])


def parse_date(yymmdd: str, kind: str, today: date):
    """بيرجع (التاريخ أو None، رسالة الغلط). قاعدة القرن:
    الميلاد: لو 20YY في المستقبل يبقى 19YY. الانتهاء: دايماً 20YY."""
    if not re.fullmatch(r"\d{6}", yymmdd):
        return None, "التاريخ لازم يبقى 6 أرقام (سنة شهر يوم)"
    yy, mm, dd = int(yymmdd[:2]), int(yymmdd[2:4]), int(yymmdd[4:])
    if not 1 <= mm <= 12:
        return None, f"الشهر {mm:02d} مش موجود"
    year = 2000 + yy
    if kind == "dob":
        try:
            if date(year, mm, 1) > today:
                year -= 100
        except ValueError:
            year -= 100
    try:
        return date(year, mm, dd), None
    except ValueError:
        return None, f"اليوم {dd:02d} مش موجود في شهر {mm:02d}"


def country_code(raw: str) -> str:
    return raw.replace("<", "")


def run(p, today=None):
    today = today or date.today()
    out = []
    dob, e1 = parse_date(p["dob"], "dob", today)
    exp, e2 = parse_date(p["expiry"], "expiry", today)

    if dob:
        if dob > today:
            out.append(result("LG_DOB_FUTURE", "fail", "high", "dob", "تاريخ الميلاد في المستقبل", found=dob.isoformat()))
        else:
            out.append(result("LG_DOB_VALID", "pass", "high", "dob", "تاريخ الميلاد تاريخ صحيح", found=dob.isoformat()))
    else:
        out.append(result("LG_DOB_VALID", "fail", "high", "dob", "تاريخ الميلاد مش صحيح: " + e1, found=p["dob"]))

    if exp:
        out.append(result("LG_EXP_VALID", "pass", "high", "expiry", "تاريخ الانتهاء تاريخ صحيح", found=exp.isoformat()))
    else:
        out.append(result("LG_EXP_VALID", "fail", "high", "expiry", "تاريخ الانتهاء مش صحيح: " + e2, found=p["expiry"]))

    if dob and exp:
        if exp <= dob:
            out.append(result("LG_EXP_AFTER_DOB", "fail", "high", "dob,expiry", "تاريخ الانتهاء قبل تاريخ الميلاد"))
        else:
            out.append(result("LG_EXP_AFTER_DOB", "pass", "high", "dob,expiry", "تاريخ الانتهاء بعد الميلاد"))
    if exp:
        if exp < today:
            out.append(result("LG_EXPIRED", "warn", "low", "expiry", "الجواز منتهي الصلاحية", found=exp.isoformat()))
        elif (exp - today).days > 366 * 10 + 3:
            out.append(result("LG_EXP_TOO_FAR", "fail", "medium", "expiry",
                              "تاريخ الانتهاء بعيد أكتر من 10 سنين — مفيش جواز بالصلاحية دي", found=exp.isoformat()))
        else:
            out.append(result("LG_EXPIRED", "pass", "low", "expiry", "الجواز ساري"))
    if dob and dob <= today:
        age = (today - dob).days // 365
        if age > 120:
            out.append(result("LG_AGE", "fail", "medium", "dob", f"العمر مش منطقي ({age} سنة)", "0–120", str(age)))
        else:
            out.append(result("LG_AGE", "pass", "medium", "dob", f"العمر منطقي ({age} سنة)"))

    if p["sex"] in ("M", "F", "<"):
        out.append(result("LG_SEX", "pass", "high", "sex", "خانة النوع صحيحة", "M / F / <", p["sex"]))
    else:
        out.append(result("LG_SEX", "fail", "high", "sex", "خانة النوع لازم تبقى M أو F أو <", "M / F / <", p["sex"]))

    for f, label in (("issuer", "الدولة المُصدِرة"), ("nationality", "الجنسية")):
        code = country_code(p[f])
        if code in CODES:
            out.append(result(f"LG_{f.upper()}", "pass", "medium", f, f"كود {label} موجود ({code})", found=code))
        else:
            out.append(result(f"LG_{f.upper()}", "fail", "medium", f, f"كود {label} مش موجود في قايمة الدول", found=code or "—"))
    if country_code(p["issuer"]) != country_code(p["nationality"]):
        out.append(result("LG_ISSUER_NAT", "warn", "low", "issuer,nationality",
                          "الجنسية مختلفة عن الدولة المُصدِرة (ممكن تبقى طبيعية، بس تستاهل نظرة)"))

    name = p["name"]
    if not p["surname"]:
        out.append(result("LG_NAME", "fail", "medium", "name", "الاسم الأخير فاضي"))
    elif re.search(r"[^A-Z<]", name):
        out.append(result("LG_NAME", "fail", "medium", "name", "خانة الاسم فيها أرقام أو رموز"))
    elif re.search(r"[A-Z]<{3,}[A-Z]", name.rstrip("<")):
        out.append(result("LG_NAME", "warn", "low", "name", "في فراغ غريب جوه الاسم"))
    else:
        out.append(result("LG_NAME", "pass", "medium", "name", "صيغة الاسم صحيحة"))
    return out
