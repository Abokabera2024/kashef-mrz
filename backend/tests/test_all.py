import random
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.core.checkdigits import compute
from app.core.parser import parse
from app.core.report import check
from app.main import app
from synth.generator import random_mrz
from synth.tamper import tamper, TYPES

L1 = "P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<"
L2 = "L898902C36UTO7408122F1204159ZE184226B<<<<<10"
TODAY = date(2026, 12, 8)


def test_icao_check_digits():
    assert compute("L898902C3") == "6"
    assert compute("740812") == "2"
    assert compute("120415") == "9"
    assert compute("ZE184226B<<<<<") == "1"


def test_parser_fields():
    p = parse(L1, L2)
    assert p["surname"] == "ERIKSSON" and p["given_names"] == "ANNA MARIA"
    assert p["passport_no"] == "L898902C3" and p["nationality"] == "UTO"


def test_icao_sample_clean_but_expired():
    r = check(L1, L2, today=TODAY)
    assert r["counts"]["fail"] == 0
    assert any(c["id"] == "LG_EXPIRED" and c["status"] == "warn" for c in r["checks"])


@pytest.mark.parametrize("bad", ["", "abc", "P<" + "<" * 80, "!!!@@@", "P<EGY" + "Ü" * 39])
def test_bad_input_never_crashes(bad):
    r = check(bad, bad)
    assert r["level"] in ("notice", "suspicious", "high")


def test_generator_no_false_positives():
    rng = random.Random(7)
    for _ in range(3000):
        assert check(*random_mrz(rng))["counts"]["fail"] == 0


@pytest.mark.parametrize("kind", ["dob_digit", "expiry_digit", "check_digit_only"])
def test_tamper_detected(kind):
    rng = random.Random(3)
    for _ in range(300):
        a, b, _ = tamper(*random_mrz(rng), kind, rng)
        assert check(a, b)["level"] in ("suspicious", "high")


def test_deterministic():
    assert check(L1, L2, today=TODAY) == check(L1, L2, today=TODAY)


def test_ocr_confusion_marked_as_read_error():
    bad = L2[:13] + "74O812" + L2[19:]  # O بدل 0
    r = check(L1, bad, source="image")
    assert r["ocr_fixes"] and r["counts"]["fail"] == 0
    r2 = check(L1, L2[:14] + "5" + L2[15:], source="image", low_confidence=[[2, 14]])
    assert any(c["status"] == "read_error" for c in r2["checks"])


def test_api():
    c = TestClient(app)
    assert c.get("/api/v1/health").json() == {"status": "ok"}
    r = c.post("/api/v1/check-text", json={"line1": L1, "line2": L2})
    assert r.status_code == 200 and "risk_score" in r.json()
    assert c.post("/api/v1/check-text", json={"line1": 1}).status_code == 422
    assert len(c.get("/api/v1/samples").json()) >= 5
    assert c.get("/").status_code == 200


def test_repair_only_with_seen_alternative():
    # رقم تاريخ الميلاد اتغيّر: 7408122 → 7408152 (الخانة 17)
    forged = L2[:17] + "5" + L2[18:]
    # الحرف ضعيف بس القرايات التانية ماشافتش «2» → يفضل فشل (مايتحسبش غلطة قراءة)
    r = check(L1, forged, source="image", low_confidence=[[2, 17, "6"]])
    assert any(c["id"] == "CD_DOB" and c["status"] == "fail" for c in r["checks"])
    # لو قراية تانية شافت «S» (شبه 5) — مش «2» برضه → فشل
    r = check(L1, forged, source="image", low_confidence=[[2, 17, "S"]])
    assert any(c["id"] == "CD_DOB" and c["status"] == "fail" for c in r["checks"])
