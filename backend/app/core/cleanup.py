"""تصحيح أخطاء القراءة (OCR) الشائعة حسب نوع الحقل، مع تسجيل كل تصحيح."""
import re

from .parser import FIELDS

TO_DIGIT = {"O": "0", "Q": "0", "D": "0", "I": "1", "L": "1", "Z": "2", "S": "5", "B": "8", "G": "6"}
TO_ALPHA = {"0": "O", "1": "I", "2": "Z", "5": "S", "8": "B", "6": "G"}

NUMERIC = ["passport_cd", "dob", "dob_cd", "expiry", "expiry_cd", "composite_cd"]
ALPHA = ["doc_type", "issuer", "name", "nationality", "sex"]

# بدائل الحرف المحتملة لما نجرّب نصلّح رقم تحقق فاشل
CONFUSIONS = {
    "0": "OQD8", "O": "0QD", "Q": "0O", "D": "0O",
    "1": "IL7T", "I": "1L", "L": "1I", "7": "1Z", "T": "1",
    "M": "RN", "R": "M", "N": "HM", "H": "N", "U": "V0", "V": "U", "W": "V",
    "2": "Z", "Z": "27", "5": "S6", "S": "58", "8": "B3", "B": "8",
    "6": "G5", "G": "6", "3": "8", "4": "A", "A": "4", "<": "KC", "K": "<", "C": "<",
}


FILLER_RUN = re.compile(r"[<KLC]{4,}")
FILLER_ONE = re.compile(r"(?<=<)[KLC](?=<)")


def fix_fillers(line, n=0, fixes=None):
    fixes = [] if fixes is None else fixes
    """علامة < كتير بتتقري K أو L أو C. أي سلسلة طويلة منهم تبقى فراغات."""
    def sub(m):
        for i, c in enumerate(m.group()):
            if c != "<":
                fixes.append({"line": n, "pos": m.start() + i, "from": c, "to": "<", "field": "filler"})
        return "<" * len(m.group())
    line = FILLER_RUN.sub(sub, line)
    return FILLER_ONE.sub(sub, line)


def clean(lines):
    fixes = []
    l1 = lines[0][:5] + fix_fillers(lines[0][5:], 1, [])
    l2 = lines[1][:28] + fix_fillers(lines[1][28:], 2, [])
    for n, (old, new) in enumerate(((lines[0], l1), (lines[1], l2)), 1):
        for i, (a, b) in enumerate(zip(old, new)):
            if a != b:
                fixes.append({"line": n, "pos": i, "from": a, "to": b, "field": "filler"})
    l = [list(l1), list(l2)]
    for group, table in ((NUMERIC, TO_DIGIT), (ALPHA, TO_ALPHA)):
        for f in group:
            ln, a, b = FIELDS[f]
            for i in range(a, b):
                c = l[ln - 1][i]
                if c in table:
                    l[ln - 1][i] = table[c]
                    fixes.append({"line": ln, "pos": i, "from": c, "to": table[c], "field": f})
    return ("".join(l[0]), "".join(l[1])), fixes
