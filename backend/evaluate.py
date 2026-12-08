"""قياس نسبة الكشف ونسبة الإنذارات الكاذبة على داتا المولّد.
التشغيل: python evaluate.py  → بيكتب app/data/eval_results.json (الواجهة بتعرضه)."""
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from app.core.report import check  # noqa: E402
from synth.generator import random_mrz  # noqa: E402
from synth.tamper import tamper, TYPES  # noqa: E402

N_CLEAN, N_TAMPER, SEED = 10000, 2000, 42


def main():
    rng = random.Random(SEED)
    t = time.time()
    fp = sum(check(*random_mrz(rng))["level"] != "clean" for _ in range(N_CLEAN))
    rows = []
    for kind, label in TYPES.items():
        flagged = suspicious = 0
        for _ in range(N_TAMPER):
            a, b, _ = tamper(*random_mrz(rng), kind, rng)
            lvl = check(a, b)["level"]
            flagged += lvl != "clean"
            suspicious += lvl in ("suspicious", "high")
        rows.append({"type": kind, "label": label,
                     "flagged": round(100 * flagged / N_TAMPER, 1),
                     "suspicious": round(100 * suspicious / N_TAMPER, 1)})
    res = {"seed": SEED, "clean_samples": N_CLEAN, "tamper_samples_per_type": N_TAMPER,
           "false_positive_rate": round(100 * fp / N_CLEAN, 2), "by_type": rows,
           "seconds": round(time.time() - t, 1)}
    out = Path(__file__).parent / "app" / "data" / "eval_results.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
