"""حساب أرقام التحقق حسب ICAO Doc 9303 (الأوزان 7-3-1)."""

WEIGHTS = (7, 3, 1)


def char_value(c: str) -> int:
    if c.isdigit():
        return int(c)
    if "A" <= c <= "Z":
        return ord(c) - 55  # A=10 ... Z=35
    return 0  # '<' وأي حرف تاني


def compute(s: str) -> str:
    total = sum(char_value(c) * WEIGHTS[i % 3] for i, c in enumerate(s))
    return str(total % 10)


def verify(field: str, digit: str) -> bool:
    return compute(field) == digit


def composite_source(line2: str) -> str:
    return line2[0:10] + line2[13:20] + line2[21:43]
