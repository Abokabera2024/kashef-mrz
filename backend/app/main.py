"""السيرفر (FastAPI) + الواجهة على نفس العنوان."""
import json
import random
from pathlib import Path
from typing import List, Optional, Union

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .core.report import check
from .core.validators.logic import COUNTRIES
from .core.validators.country import RULES

ROOT = Path(__file__).resolve().parent
FRONT = ROOT.parents[1] / "frontend"

app = FastAPI(title="كاشف — فحص MRZ جوازات السفر", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class TextIn(BaseModel):
    line1: str = Field(..., max_length=120)
    line2: str = Field(..., max_length=120)
    source: str = Field("text", pattern="^(text|image)$")
    low_confidence: Optional[List[List[Union[int, str]]]] = Field(None, max_length=88)


@app.post("/api/v1/check-text")
def check_text(body: TextIn):
    return check(body.line1, body.line2, body.source, body.low_confidence)


@app.get("/api/v1/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/rules/countries")
def countries():
    return {"count": len(COUNTRIES["codes"]), "codes": COUNTRIES["codes"], "rules": RULES}


@app.get("/api/v1/samples")
def samples():
    from synth.generator import random_mrz
    from synth.tamper import tamper, TYPES
    rng = random.Random()
    out = [{"label": "عينة ICAO الرسمية (Doc 9303)",
            "line1": "P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<",
            "line2": "L898902C36UTO7408122F1204159ZE184226B<<<<<10"}]
    a, b = random_mrz(rng)
    out.append({"label": "جواز وهمي سليم", "line1": a, "line2": b})
    for kind in ("dob_digit", "expiry_digit", "passport_digit", "recompute"):
        a, b, _ = tamper(*random_mrz(rng), kind, rng)
        out.append({"label": "متلاعب فيه: " + TYPES[kind], "line1": a, "line2": b})
    return out


@app.get("/api/v1/stats")
def stats():
    f = ROOT / "data" / "eval_results.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


# الواجهة على الجذر (نفس الملفات اللي على GitHub Pages)
app.mount("/", StaticFiles(directory=FRONT, html=True), name="front")
