import streamlit as st
import pandas as pd

from knowledge_base import get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history


# =========================
# إعداد الصفحة
# =========================

st.set_page_config(
    page_title="AutoDoctor | نظام تشخيص السيارات",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()


# =========================
# التصميم الاحترافي CSS
# =========================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif;
}

.stApp {
    background-color: #0B1120;
    color: #F1F5F9;
    direction: rtl;
}

section[data-testid="stSidebar"] {
    background-color: #111827;
    border-left: 1px solid #243247;
}

section[data-testid="stSidebar"] * {
    color: #E2E8F0;
    font-family: 'Cairo', sans-serif;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #2DD4BF;
    text-align: center;
    margin-bottom: 0;
}

.subtitle {
    text-align: center;
    color: #94A3B8;
    font-size: 17px;
    margin-bottom: 30px;
}

.section-title {
    color: #2DD4BF;
    font-size: 24px;
    font-weight: 800;
    margin-top: 20px;
}

.info-card {
    background: linear-gradient(135deg, #172338, #111827);
    border: 1px solid #2B3A50;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 15px;
    text-align: right;
}

.result-card {
    background: linear-gradient(135deg, #172338, #111827);
    border: 1px solid #2DD4BF;
    border-radius: 18px;
    padding: 25px;
    margin-top: 15px;
    text-align: right;
}

.card-title {
    color: #94A3B8;
    font-size: 15px;
    font-weight: 600;
}

.card-value {
    color: #F8FAFC;
    font-size: 22px;
    font-weight: 800;
    margin-top: 8px;
}

.highlight {
    color: #2DD4BF;
}

div.stButton > button {
    background: linear-gradient(90deg, #0D9488, #2DD4BF);
    color: #0B1120;
    border: none;
    border-radius: 12px;
    padding: 12px 20px;
    font-weight: 800;
    font-family: 'Cairo', sans-serif;
    width: 100%;
    transition: 0.3s;
}

div.stButton > button:hover {
    background: #5EEAD4;
    color: #0B1120;
    border: none;
}

div[data-testid="stForm"] {
    background-color: #111827;
    border: 1px solid #26364D;
    border-radius: 18px;
    padding: 25px;
}

div[data-testid="stMetric"] {
    background-color: #172338;
    border: 1px solid #2B3A50;
    padding: 15px;
    border-radius: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #94A3B8;
}

div[data-testid="stMetricValue"] {
    color: #2DD4BF;
}

hr {
    border-color: #26364D;
}

</style>
""", unsafe_allow_html=True)


# =========================
# الشريط الجانبي
# =========================

with st.sidebar:

    st.markdown("""
    <div style="text-align:center; padding:20px 0;">
        <div style="font-size:60px;">🚗</div>
        <h2 style="color:#2DD4BF;">AutoDoctor</h2>
        <p style="color:#94A3B8;">Expert Car Diagnosis System</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "القائمة الرئيسية",
        [
            "🏠 الرئيسية والتشخيص",
            "📋 سجل التشخيصات",
            "ℹ️ عن المشروع"
        ]
    )

    st.divider()

    st.markdown("""
    <div style="text-align:center;color:#64748B;font-size:13px;">
        AutoDoctor © 2026<br>
        نظام خبير لتشخيص أعطال السيارات
    </div>
    """, unsafe_allow_html=True)


# =========================
# الصفحة الرئيسية
# =========================

if page == "🏠 الرئيسية والتشخيص":

    st.markdown(
        '<div class="main-title">🚗 AutoDoctor</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">النظام الخبير الذكي للتشخيص المبدئي لأعطال السيارات</div>',
        unsafe_allow_html=True
    )

    history = get_history()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "إجمالي التشخيصات",
            len(history)
        )

    with col2:
        st.metric(
            "عدد الأعراض المتاحة",
            len(get_all_symptoms())
        )

    with col3:
        st.metric(
            "حالة النظام",
            "جاهز للعمل"
        )

    st.markdown(
        '<div class="section-title">🔍 تشخيص عطل السيارة</div>',
        unsafe_allow_html=True
    )

    with st.form("diagnosis_form"):

        st.markdown("### 🚘 بيانات السيارة")

        col1, col2, col3 = st.columns(3)

        with col1:
            car_make = st.text_input(
                "ماركة السيارة",
                placeholder="مثال: Toyota"
            )

        with col2:
            car_model = st.text_input(
                "موديل السيارة",
                placeholder="مثال: Corolla"
            )

        with col3:
            car_year = st.number_input(
                "سنة الصنع",
                min_value=1990,
                max_value=2026,
                value=2020,
                step=1
            )

        st.divider()

        st.markdown("### 🛠️ اختر أعراض السيارة")

        selected_symptoms = st.multiselect(
            "حدد الأعراض التي تظهر على السيارة:",
            options=get_all_symptoms(),
            placeholder="اضغط هنا لاختيار الأعراض...",
        )

        submitted = st.form_submit_button(
            "🔍 تشخيص العطل الآن"
        )

    if submitted:

        if not selected_symptoms:

            st.warning("⚠️ من فضلك اختار عرضًا واحدًا على الأقل.")

        else:

            result, score = diagnose(selected_symptoms)

            save_diagnosis(
                car_make,
                car_model,
                car_year,
                selected_symptoms,
                result
            )

            st.session_state["last_result"] = {
                "result": result,
                "score": score,
                "car_make": car_make,
                "car_model": car_model,
                "car_year": car_year,
                "selected_symptoms": selected_symptoms
            }

            st.success("تم التشخيص وحفظ الحالة بنجاح.")

    # عرض آخر نتيجة
    if "last_result" in st.session_state:

        last = st.session_state["last_result"]
        result = last["result"]
        score = last["score"]

        st.markdown(
            '<div class="section-title">📊 نتيجة التشخيص</div>',
            unsafe_allow_html=True
        )

        st.markdown(f"""
        <div class="result-card">
            <div class="card-title">🚨 التشخيص المحتمل</div>
            <div class="card-value highlight">
                {result.get("diagnosis", "غير محدد")}
            </div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:

            st.markdown(f"""
            <div class="info-card">
                <div class="card-title">🔧 السبب المحتمل</div>
                <div class="card-value">
                    {result.get("cause", "غير محدد")}
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:

            st.markdown(f"""
            <div class="info-card">
                <div class="card-title">⚠️ درجة الخطورة</div>
                <div class="card-value highlight">
                    {result.get("severity", "غير محددة")}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="info-card">
            <div class="card-title">🛠️ الحل المقترح</div>
            <div class="card-value">
                {result.get("solution", "يرجى استشارة فني متخصص")}
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📌 الأعراض التي تم اختيارها")

        for symptom in last["selected_symptoms"]:
            st.markdown(f"- {symptom}")

        st.info(
            f"درجة تطابق الأعراض مع قاعدة المعرفة: {score}"
        )

        st.warning(
            "هذا التشخيص مبدئي، ويُنصح بمراجعة فني متخصص للتأكد من سبب العطل."
        )


# =========================
# سجل التشخيصات
# =========================

elif page == "📋 سجل التشخيصات":

    st.markdown(
        '<div class="main-title">📋 سجل التشخيصات</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">عرض الحالات السابقة التي تم تشخيصها وحفظها</div>',
        unsafe_allow_html=True
    )

    history = get_history()

    if history:

        columns = [
            "رقم الحالة",
            "ماركة السيارة",
            "موديل السيارة",
            "سنة الصنع",
            "الأعراض",
            "التشخيص",
            "درجة الخطورة",
            "تاريخ التشخيص"
        ]

        df = pd.DataFrame(
            history,
            columns=columns
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "عدد الحالات المسجلة",
            len(df)
        )

    else:

        st.info("لا توجد تشخيصات محفوظة حتى الآن.")


# =========================
# عن المشروع
# =========================

elif page == "ℹ️ عن المشروع":

    st.markdown(
        '<div class="main-title">ℹ️ عن AutoDoctor</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="info-card">

    <h2 class="highlight">AutoDoctor – Car Fault Diagnosis</h2>

    <p>
    AutoDoctor هو نظام خبير تم تطويره باستخدام Python،
    ويهدف إلى المساعدة في التشخيص المبدئي لأعطال السيارات
    اعتمادًا على مجموعة من الأعراض وقواعد المعرفة.
    </p>

    <h3 class="highlight">🎯 أهداف المشروع</h3>

    <ul>
        <li>تشخيص الأعطال المحتملة للسيارات.</li>
        <li>تحديد الأسباب المحتملة للأعطال.</li>
        <li>اقتراح حلول مبدئية مناسبة.</li>
        <li>حفظ سجل عمليات التشخيص.</li>
        <li>تسهيل الوصول إلى معلومات الأعطال.</li>
    </ul>

    <h3 class="highlight">💻 التقنيات المستخدمة</h3>

    <ul>
        <li>Python</li>
        <li>Streamlit</li>
        <li>SQLite</li>
        <li>Expert System</li>
        <li>Rule-Based Inference Engine</li>
    </ul>

    </div>
    """, unsafe_allow_html=True)
