import math
import pandas as pd
import streamlit as st
from typing import Optional, List, Dict
from hrv import mean_rr_from_hr, nhrv_from_rmssd_rr, phys_age_from_nhrv, bmi_from_kg_cm
from protocol import build_recommendations, REGIONS
from db import init_db, insert_submission, export_csv

st.set_page_config(page_title="حاسبة العمر الفسيولوجي – HRV (AR)", layout="centered")
st.markdown("""
<style>
html, body, [class*="css"] { direction: rtl; text-align: right; }
</style>
""", unsafe_allow_html=True)

st.title("حاسبة العمر الفسيولوجي – HRV (الطريقة #3)")
st.caption("تطبيق تثقيفي/بحثي — ليس جهازًا طبيًا")

# معايرة مخفية
A, B, MIN_AGE, MAX_AGE = 39.9, -52.24, 18, 90

with st.expander("الشرح المختصر", expanded=False):
    st.markdown("""
- **nHRV** = RMSSD / √(Mean RR)
- **Mean RR** = 60000 / HR عند إدخال النبض.
- **العمر الفسيولوجي** = clip(A + B · ln(nHRV), [Min, Max]).
""")


# Inputs
col1, col2 = st.columns(2)
with col1:
    chron_age = st.number_input("العمر (سنة)", min_value=10, max_value=100, value=35, step=1)
    weight = st.number_input("الوزن (كجم)", min_value=20.0, max_value=300.0, value=75.0, step=0.1)
    height_cm = st.number_input("الطول (سم)", min_value=80.0, max_value=250.0, value=175.0, step=0.1)
    region = st.selectbox("المنطقة / المدينة", REGIONS, index=0)

with col2:
    rmssd = st.number_input("RMSSD (ms)", min_value=1.0, value=42.0, step=0.1)
    mode = st.radio("طريقة الإدخال لسرعة القلب", options=["النبض (bpm)", "Mean RR (ms)"], index=0, horizontal=True)
    if mode.startswith("النبض"):
        hr = st.number_input("النبض الراحي (bpm)", min_value=10, max_value=240, value=60, step=1)
        rr = mean_rr_from_hr(hr)
    else:
        rr = st.number_input("Mean RR (ms)", min_value=100.0, max_value=3000.0, value=1000.0, step=1.0)
        hr = None

# Derived
bmi = bmi_from_kg_cm(weight, height_cm)
nhrv = nhrv_from_rmssd_rr(rmssd, rr) if (rmssd and rr and rr == rr) else float("nan")
phys_age = phys_age_from_nhrv(nhrv, A=A, B=B, min_age=MIN_AGE, max_age=MAX_AGE)
age_delta = (phys_age - chron_age) if (phys_age == phys_age) else float("nan")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Mean RR (ms)", f"{rr:.1f}" if rr == rr else "—")
m2.metric("nHRV", f"{nhrv:.3f}" if nhrv == nhrv else "—")
m3.metric("ln(nHRV)", f"{math.log(nhrv):.3f}" if (nhrv and nhrv>0) else "—")
m4.metric("BMI", f"{bmi:.1f}" if bmi == bmi else "—")

big1, big2 = st.columns(2)
with big1:
    st.success(f"العمر الفسيولوجي (تقديري): {phys_age:.1f} سنة" if phys_age == phys_age else "العمر الفسيولوجي: —")
with big2:
    st.info(f"فرق العمر (فسيولوجي − زمني): {age_delta:.1f} سنة" if age_delta == age_delta else "فرق العمر: —")

# Save option + compute
left, right = st.columns([2,1])
with left:
    save_to_db = st.checkbox("حفظ النتائج في SQLite", value=True)
with right:
    export_clicked = st.button("تصدير السجلات CSV")

if export_clicked:
    init_db()
    csv_path = export_csv()
    st.download_button("تحميل CSV", data=open(csv_path,"rb").read(), file_name=csv_path, mime="text/csv")

if st.button("احسب واحفظ"):
    recommendations = build_recommendations(
        chron_age=chron_age,
        phys_age=phys_age if phys_age == phys_age else None,
        bmi=bmi if bmi == bmi else None,
        nhrv=nhrv if nhrv == nhrv else None,
        hr=hr if hr is not None else None,
        region=region,
    )

    if save_to_db:
        init_db()
        insert_submission({
            "region": region,
            "chron_age": chron_age,
            "weight": weight,
            "height_cm": height_cm,
            "bmi": None if bmi != bmi else float(f"{bmi:.2f}"),
            "hr": None if hr is None else hr,
            "rr": None if rr != rr else float(f"{rr:.1f}"),
            "rmssd": rmssd,
            "nhrv": None if nhrv != nhrv else float(f"{nhrv:.4f}"),
            "phys_age": None if phys_age != phys_age else float(f"{phys_age:.1f}"),
            "age_delta": None if age_delta != age_delta else float(f"{age_delta:.1f}"),
        })
        st.success("تم الحفظ بنجاح.")
    else:
        st.caption("تم الحساب بدون حفظ.")

    if recommendations:
        df = pd.DataFrame(recommendations)
        st.subheader("جدول التوصيات")
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("لا توجد توصيات لهذه القيم.")

st.caption("الطريقة: nHRV = RMSSD / √MeanRR ثم Age = A + B · ln(nHRV). (المعايرة مخفية)")