# PhysAge – حاسبة العمر الفسيولوجي (Streamlit, Arabic, SQLite)

تطبيق **Streamlit** لحساب العمر الفسيولوجي اعتمادًا على HRV (طريقة nHRV = RMSSD / √MeanRR) مع بروتوكول توصيات ذكي حسب فرق العمر (ΔAge)، و**حفظ اختياري** للنتائج في **SQLite**.

## التشغيل محليًا
```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows
# .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```
سيفتح التطبيق على: http://localhost:8501

## الملفات
- `app.py` — واجهة Streamlit بالعربية (RTL)، مع زر **احسب واحفظ** وخيار تفعيل/تعطيل الحفظ.
- `hrv.py` — حساب MeanRR و nHRV و BMI والعمر الفسيولوجي.
- `protocol.py` — محرك التوصيات حسب ΔAge و nHRV و BMI والنبض والمنطقة.
- `db.py` — تهيئة وحفظ البيانات في SQLite (`physage.db`) + تصدير CSV.
- `requirements.txt` — الاعتمادات.
- `LICENSE` — رخصة MIT.
- `.gitignore` — تجاهل ملفات البيئة والبناء.
- `config.toml` — إعداد عنوان التطبيق بالعربية لـ Streamlit Cloud.

## ملاحظة
هذا التطبيق تعليمي/بحثي وليس جهازًا طبيًا مرخصا بعد.
