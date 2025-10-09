
# لوحة التحكم - العمر البيولوجي HRV (Streamlit)

تطبيق Streamlit بسيط لتقدير **العمر البيولوجي** بالاعتماد على HRV مع لوحات تفاعلية.
يدعم إضافة مشاركين وتصدير النتائج إلى Excel.

## النشر على Streamlit Community Cloud

1. ارفع هذا المجلد إلى مستودع على GitHub (مثلاً: `streamlit-hrv-dashboard`).
2. ادخل إلى [Streamlit Community Cloud](https://share.streamlit.io) وسجّل الدخول بحساب GitHub.
3. أنشئ تطبيقًا جديدًا وحدّد المستودع والفرع، واجعل **ملف التشغيل**: `app.py`.
4. سيتم تثبيت الحزم من `requirements.txt` تلقائيًا وتشغيل التطبيق.

> **ملاحظة**: يتم إنشاء ملفي `participants_data.csv` و `hrv_model.pkl` تلقائيًا في وقت التشغيل إن لم يكونا موجودين.

## بنية المشروع
```text
streamlit-hrv-dashboard/
├─ app.py
├─ requirements.txt
├─ .streamlit/
│  └─ config.toml
└─ README.md
```

## التطوير المحلي
```bash
pip install -r requirements.txt
streamlit run app.py
```
