# كاشف — فحص MRZ جوازات السفر

موقع بيفحص سطري الـ MRZ في جواز السفر (TD3) حسب معيار ICAO Doc 9303، وبيطلع درجة اشتباه وتقرير بالأسباب.

- **الواجهة** (`frontend/`): بتشتغل بالكامل جوه المتصفح. قراءة الصورة بـ Tesseract.js، والفحص بـ `engine.js`، والصورة مابتتبعتش لأي سيرفر.
- **الباك إند** (`backend/`): FastAPI + نفس الفحوصات بالبايثون، ومولّد بيانات وهمية (`synth/`) واختبارات pytest وقياس الدقة (`evaluate.py`).
- `backend/tests/parity.mjs` بيتأكد إن محرك المتصفح بيطلع نفس نتايج البايثون.

## التشغيل المحلي
```
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000
```
وبعدين افتح http://localhost:8000

> النتيجة مؤشر اشتباه، مش حكم قانوني.
