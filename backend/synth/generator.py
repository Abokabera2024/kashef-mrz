"""مولّد جوازات وهمية بـ MRZ صحيح 100% (مفيش بيانات أشخاص حقيقيين)."""
import random
from datetime import date, timedelta

from app.core.checkdigits import compute

SURNAMES = ["HASSAN", "IBRAHIM", "MOSTAFA", "ELSAYED", "MAHMOUD", "ABDELRAHMAN", "SALEH", "KAMAL",
            "YOUSSEF", "NASSER", "FARID", "ADEL", "SMITH", "MUELLER", "ROSSI", "GARCIA", "MARTIN"]
GIVEN = ["AHMED", "MOHAMED", "OMAR", "ALI", "KHALED", "YASSIN", "MONA", "SARA", "NOUR", "MARIAM",
         "HANA", "LAILA", "JOHN", "ANNA", "MARIA", "LUCAS", "EMMA", "YOUSSEF", "AYA"]
COUNTRIES = ["EGY"] * 5 + ["SAU", "ARE", "JOR", "KWT", "SDN", "MAR", "TUN", "FRA", "GBR", "USA", "ITA", "UTO"]
ALNUM = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def _pad(s, n):
    return (s + "<" * n)[:n]


def passport_number(rng, country):
    if country == "EGY":
        return rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ") + "".join(rng.choice("0123456789") for _ in range(8))
    return "".join(rng.choice(ALNUM) for _ in range(rng.randint(7, 9)))


def build(surname, given, country, nationality, pno, dob, sex, expiry, personal=""):
    name = surname + "<<" + "<".join(given.split())
    l1 = _pad("P<" + _pad(country, 3) + name, 44)
    pno9 = _pad(pno, 9)
    pers = _pad(personal, 14)
    personal_cd = compute(pers) if personal else "<"
    body = pno9 + compute(pno9) + _pad(nationality, 3) + dob + compute(dob) + sex + \
        expiry + compute(expiry) + pers + personal_cd
    comp = compute(body[0:10] + body[13:20] + body[21:43])
    return l1, body + comp


def random_mrz(rng=None, today=None):
    rng = rng or random.Random()
    today = today or date.today()
    country = rng.choice(COUNTRIES)
    nat = country if rng.random() > 0.05 else rng.choice(COUNTRIES)
    age_days = rng.randint(1 * 365, 85 * 365)
    dob = today - timedelta(days=age_days)
    expiry = today + timedelta(days=rng.randint(30, 9 * 365))
    personal = "".join(rng.choice("0123456789") for _ in range(14)) if rng.random() < 0.5 else ""
    given = " ".join(rng.sample(GIVEN, rng.randint(1, 2)))
    return build(rng.choice(SURNAMES), given, country, nat, passport_number(rng, country),
                 dob.strftime("%y%m%d"), rng.choice("MF"), expiry.strftime("%y%m%d"), personal)


if __name__ == "__main__":
    for _ in range(3):
        print(*random_mrz(), sep="\n", end="\n\n")
