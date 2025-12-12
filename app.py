import streamlit as st
import pandas as pd
import joblib

# ==============================
# 1) إعداد الصفحة العامة
# ==============================
st.set_page_config(
    page_title="نظام توقّع قبول الطالب في الجامعة",
    page_icon="🎓",
    layout="centered"
)

# ==============================
# 2) تنسيق (CSS) للصفحة – ألوان وردية وشكل احترافي
# ==============================
st.markdown("""
    <style>
    /* خلفية الصفحة */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #ffe6f2, #ffffff);
    }

    /* إزالة الهوامش الزايدة */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* العنوان الرئيسي */
    .main-title {
        text-align: center;
        color: #c2185b;
        font-size: 40px;
        font-weight: 700;
        margin-bottom: 0.2rem;
        font-family: "Segoe UI", sans-serif;
    }

    /* العنوان الفرعي */
    .sub-title {
        text-align: center;
        color: #555;
        font-size: 16px;
        margin-bottom: 2rem;
    }

    /* كرت لاحتواء النموذج */
    .card {
        background: #ffffff;
        padding: 1.8rem 2.2rem;
        border-radius: 20px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.06);
        border: 1px solid #f8bbd0;
    }

    /* عناوين الحقول */
    label, .stRadio label {
        font-weight: 600 !important;
        color: #c2185b !important;
    }

    /* زر التنبؤ */
    .stButton button {
        background: linear-gradient(90deg, #ec407a, #d81b60);
        color: white;
        border-radius: 999px;
        border: none;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        font-size: 16px;
    }
    .stButton button:hover {
        background: linear-gradient(90deg, #f06292, #e91e63);
    }

    /* صندوق النتيجة */
    .result-box {
        background: #fff3f7;
        padding: 1.4rem 1.6rem;
        border-radius: 18px;
        border: 1px solid #f8bbd0;
        margin-top: 1.2rem;
    }

    .result-title {
        font-size: 20px;
        font-weight: 700;
        color: #ad1457;
        margin-bottom: 0.4rem;
    }

    .result-number {
        font-size: 34px;
        font-weight: 800;
        color: #d81b60;
    }

    .result-note {
        font-size: 14px;
        color: #555;
    }
    </style>
""", unsafe_allow_html=True)

# ==============================
# 3) تحميل الموديل وأسماء الأعمدة
# ==============================
@st.cache_resource
def load_model_and_features():
    model = joblib.load("best_model.pkl")
    feature_cols = joblib.load("feature_columns.pkl")  # نفس الأعمدة اللي درّبنا عليها
    return model, feature_cols

rf_model, feature_columns = load_model_and_features()

# ==============================
# 4) العنوان
# ==============================
st.markdown('<div class="main-title">🎓 نظام توقّع احتمال قبول الطالب</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">أدخِل بيانات الطالب، والنظام سيقدّر لك احتمال القبول في الجامعة وفقًا للموديل الذي درّبتيه</div>', unsafe_allow_html=True)

# ==============================
# 5) نموذج إدخال البيانات (بدون خطوط / sliders)
# ==============================
st.markdown('<div class="card">', unsafe_allow_html=True)

st.markdown("### 📋 أدخِل بيانات الطالب")

col1, col2 = st.columns(2)

with col1:
    gre = st.number_input("درجة GRE", min_value=260, max_value=340, value=320, step=1)
    uni_rating = st.selectbox("تصنيف الجامعة (1 إلى 5)", options=[1, 2, 3, 4, 5], index=3)
    sop = st.number_input("قوة رسالة الدافع (SOP) من 1 إلى 5", min_value=1.0, max_value=5.0, value=4.5, step=0.5)

with col2:
    toefl = st.number_input("درجة TOEFL", min_value=0, max_value=120, value=110, step=1)
    lor = st.number_input("قوة خطاب التوصية (LOR) من 1 إلى 5", min_value=1.0, max_value=5.0, value=4.5, step=0.5)
    cgpa = st.number_input("المعدل التراكمي (CGPA) من 0 إلى 10", min_value=0.0, max_value=10.0, value=8.5, step=0.1)

st.write("")
research_choice = st.radio("هل لدى الطالب خبرة بحثية؟", ["لا", "نعم"], horizontal=True)
research = 1 if research_choice == "نعم" else 0

st.write("")

# ==============================
# 6) زر التنبؤ
# ==============================
predict_btn = st.button("🔮 احسب احتمال القبول", use_container_width=True)

if predict_btn:
    # نرتّب القيم بنفس ترتيب feature_columns (مهم جدًا عشان مشاكل LOR ومسافات الأسماء)
    input_row = {
        "GRE Score": gre,
        "TOEFL Score": toefl,
        "University Rating": uni_rating,
        "SOP": sop,
        "LOR ": lor,     # لاحظ المسافة بعد LOR عشان تطابق اسم العمود في الداتا الأصلية
        "CGPA": cgpa,
        "Research": research
    }

    # نبني DataFrame بترتيب الأعمدة الأصلي
    input_df = pd.DataFrame([[input_row[c] for c in feature_columns]], columns=feature_columns)

    # تنبؤ
    pred = rf_model.predict(input_df)[0]   # بين 0 و 1
    prob = float(pred) * 100

    # نص تفسيري حسب النسبة
    if prob >= 80:
        level = "احتمال القبول عالي جدًا 🎉"
        note = "الطالب يمتلك فرص ممتازة للقبول، لكن يبقى القرار النهائي للجامعة."
    elif prob >= 60:
        level = "احتمال القبول جيد 👍"
        note = "فرص جيدة، لكن من الأفضل تقوية بعض الجوانب مثل GRE أو CGPA."
    elif prob >= 40:
        level = "احتمال القبول متوسط ⚠️"
        note = "الوضع يحتاج تحسين في عدة معايير لرفع فرصة القبول."
    else:
        level = "احتمال القبول ضعيف ❌"
        note = "يُنصح بالتركيز على رفع الدرجات أو اكتساب خبرة بحثية إضافية."

    # عرض النتيجة داخل كرت جميل
    st.markdown("""
        <div class="result-box">
            <div class="result-title">نتيجة التوقّع</div>
            <div class="result-number">{:.1f}%</div>
            <div class="result-note">{}</div>
        </div>
    """.format(prob, level + " — " + note), unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)