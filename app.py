
import streamlit as st
import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
import plotly.express as px
from pathlib import Path
import io
import os

# -----------------------------
# إعداد الصفحة
# -----------------------------
st.set_page_config(layout="wide", page_title="Dashboard العمر البيولوجي HRV", page_icon="❤️")

st.markdown(
    '''
    <style>
    /* محاولة دعم RTL للعناصر النصية */
    .stMarkdown, .stText, .stSelectbox, .stNumberInput, .stSlider, .stDataFrame { direction: rtl; text-align: right; }
    /* جعل رسومات Plotly تمتد بكامل العرض */
    .element-container { width: 100% !important; }
    </style>
    ''',
    unsafe_allow_html=True
)

DATA_FILE = Path("participants_data.csv")
MODEL_FILE = Path("hrv_model.pkl")

# -----------------------------
# أدوات مساعدة
# -----------------------------
@st.cache_data(show_spinner=False)
def load_or_create_data():
    if DATA_FILE.exists():
        df = pd.read_csv(DATA_FILE)
    else:
        np.random.seed(42)
        df = pd.DataFrame({
            "ParticipantID": range(1, 101),
            "Age": np.random.randint(20, 70, 100),
            "HRV": np.random.randint(30, 120, 100),
            "Gender": np.random.randint(0, 2, 100)  # 1=ذكر, 0=أنثى
        })
        df.to_csv(DATA_FILE, index=False)
    # ضمان الأنواع
    df["Gender"] = df["Gender"].astype(int)
    return df

@st.cache_resource(show_spinner=False)
def load_or_train_model(participants: pd.DataFrame):
    try:
        model = joblib.load(MODEL_FILE)
    except Exception:
        model = RandomForestRegressor(n_estimators=200, random_state=42)
        y_dummy = participants["Age"] - (participants["HRV"] - 60)/10
        model.fit(participants[["Age", "HRV", "Gender"]], y_dummy)
        joblib.dump(model, MODEL_FILE)
    return model

def national_recommendation(diff, q1, q3):
    if diff <= q1:
        return "معدل HRV ممتاز. حافظ على أسلوب الحياة الصحي!"
    elif diff <= q3:
        return "العمر البيولوجي قريب من العمر الفعلي. يمكن تحسين الصحة بالنوم الجيد والنشاط البدني."
    else:
        return "العمر البيولوجي أعلى من العمر الفعلي. ينصح بزيادة النشاط البدني وتقليل التوتر."

def health_category(diff, q1, q3):
    if diff <= q1:
        return "أفضل 25%"
    elif diff <= q3:
        return "متوسط 50%"
    else:
        return "أسوأ 25%"

# -----------------------------
# 1️⃣ البيانات + 2️⃣ النموذج
# -----------------------------
participants = load_or_create_data()
model = load_or_train_model(participants)

# -----------------------------
# 3️⃣ حساب العمر البيولوجي والفئات
# -----------------------------
participants["BiologicalAge"] = model.predict(participants[["Age","HRV","Gender"]])
participants["AgeDiff"] = participants["BiologicalAge"] - participants["Age"]
q1 = participants["AgeDiff"].quantile(0.25)
q3 = participants["AgeDiff"].quantile(0.75)

participants["NationalRecommendation"] = participants["AgeDiff"].apply(lambda d: national_recommendation(d, q1, q3))
participants["Category"] = participants["AgeDiff"].apply(lambda d: health_category(d, q1, q3))

# -----------------------------
# الشريط الجانبي
# -----------------------------
st.sidebar.header("إضافة مشارك جديد")
with st.sidebar.form("add_participant"):
    age_input = st.number_input("العمر الفعلي", min_value=10, max_value=100, value=30)
    hrv_input = st.number_input("HRV (ms)", min_value=10, max_value=200, value=60)
    gender_input = st.selectbox("الجنس", ["ذكر", "أنثى"])
    submitted = st.form_submit_button("إضافة المشارك")

if submitted:
    new_id = int(participants["ParticipantID"].max()) + 1 if len(participants) else 1
    gender_val = 1 if gender_input == "ذكر" else 0

    new_participant = pd.DataFrame({
        "ParticipantID": [new_id],
        "Age": [age_input],
        "HRV": [hrv_input],
        "Gender": [gender_val]
    })
    new_participant["BiologicalAge"] = model.predict(new_participant[["Age","HRV","Gender"]])
    new_participant["AgeDiff"] = new_participant["BiologicalAge"] - new_participant["Age"]
    new_participant["NationalRecommendation"] = new_participant["AgeDiff"].apply(lambda d: national_recommendation(d, q1, q3))
    new_participant["Category"] = new_participant["AgeDiff"].apply(lambda d: health_category(d, q1, q3))

    participants = pd.concat([participants, new_participant], ignore_index=True)
    participants.to_csv(DATA_FILE, index=False)
    st.sidebar.success(f"تمت إضافة المشارك رقم {new_id}")

# -----------------------------
# 5️⃣ Dashboard
# -----------------------------
st.title("لوحة التحكم - العمر البيولوجي HRV")

# فلترة
st.subheader("فلترة المشاركين")
age_min, age_max = int(participants["Age"].min()), int(participants["Age"].max())
age_range = st.slider("العمر", age_min, age_max, (age_min, age_max))

gender_filter = st.multiselect("الجنس", ["ذكر", "أنثى"], default=["ذكر", "أنثى"])
category_filter = st.multiselect("الفئة الصحية", ["أفضل 25%","متوسط 50%","أسوأ 25%"], default=["أفضل 25%","متوسط 50%","أسوأ 25%"])

gender_map = {1: "ذكر", 0: "أنثى"}
inv_gender_map = {"ذكر": 1, "أنثى": 0}

filtered = participants[
    (participants["Age"] >= age_range[0]) &
    (participants["Age"] <= age_range[1]) &
    (participants["Gender"].map(gender_map).isin(gender_filter)) &
    (participants["Category"].isin(category_filter))
].copy()

# عرض الجدول
st.dataframe(filtered, use_container_width=True)

# -----------------------------
# 6️⃣ رسومات Plotly
# -----------------------------
st.subheader("العمر الفعلي مقابل العمر البيولوجي")
fig = px.scatter(
    filtered, x="Age", y="BiologicalAge", color="Category",
    hover_data=["ParticipantID", "HRV", "Gender"],
    color_discrete_map={"أفضل 25%": "green", "متوسط 50%": "orange", "أسوأ 25%": "red"},
    labels={"Age": "العمر الفعلي", "BiologicalAge": "العمر البيولوجي"}
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("توزيع HRV")
fig2 = px.histogram(
    filtered, x="HRV", color="Category", barmode="overlay",
    color_discrete_map={"أفضل 25%": "green", "متوسط 50%": "orange", "أسوأ 25%": "red"},
    labels={"HRV": "تقلب معدل ضربات القلب (ms)"}
)
st.plotly_chart(fig2, use_container_width=True)

# -----------------------------
# 7️⃣ التحليل الوطني المتقدم
# -----------------------------
st.subheader("التحليل الوطني المتقدم")

# متوسط العمر البيولوجي حسب الفئة والجنس
avg_bio = filtered.groupby(["Category", "Gender"]).BiologicalAge.mean().reset_index()
fig_avg = px.bar(
    avg_bio, x="Category", y="BiologicalAge", color="Gender",
    barmode="group", title="متوسط العمر البيولوجي حسب الفئة والجنس",
    labels={"Category": "الفئة", "BiologicalAge": "متوسط العمر البيولوجي", "Gender": "الجنس"}
)
st.plotly_chart(fig_avg, use_container_width=True)

# أفضل وأسوأ 10% مشاركين
if len(filtered) > 0:
    top_10 = filtered.nlargest(max(1, int(len(filtered) * 0.1)), "BiologicalAge")
    bottom_10 = filtered.nsmallest(max(1, int(len(filtered) * 0.1)), "BiologicalAge")

    st.markdown("### أفضل 10% مشاركين (أصغر عمر بيولوجي)")
    st.dataframe(bottom_10[["ParticipantID", "Age", "HRV", "BiologicalAge", "Category", "NationalRecommendation"]], use_container_width=True)

    st.markdown("### أسوأ 10% مشاركين (أكبر عمر بيولوجي)")
    st.dataframe(top_10[["ParticipantID", "Age", "HRV", "BiologicalAge", "Category", "NationalRecommendation"]], use_container_width=True)
else:
    st.info("لا توجد بيانات ضمن المرشّحات الحالية.")

# Heatmap
heatmap = px.density_heatmap(
    filtered, x="Age", y="HRV", z="BiologicalAge",
    histfunc="avg", nbinsx=20, nbinsy=20, color_continuous_scale="Viridis",
    title="Heatmap متوسط العمر البيولوجي حسب العمر الفعلي وHRV",
    labels={"Age": "العمر", "HRV": "HRV (ms)"}
)
st.plotly_chart(heatmap, use_container_width=True)

# -----------------------------
# 8️⃣ تصدير التقرير
# -----------------------------
st.subheader("تصدير البيانات")
output = io.BytesIO()
filtered.to_excel(output, index=False, sheet_name="FilteredParticipants")
st.download_button(
    "تحميل التقرير Excel",
    data=output.getvalue(),
    file_name="Filtered_Participants_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

# -----------------------------
# تذييل
# -----------------------------
with st.expander("حول التطبيق"):
    st.markdown("""
    - هذا التطبيق يقدّر **العمر البيولوجي** بالاعتماد على HRV باستخدام نموذج Random Forest مبسّط للتجربة.
    - يتم إنشاء البيانات تلقائياً عند أول تشغيل ويمكنك إضافة مشاركين جدد من الشريط الجانبي.
    - يمكنك نشره مباشرة على **Streamlit Community Cloud**.
    """)
