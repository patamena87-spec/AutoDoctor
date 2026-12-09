
import streamlit as st
from datetime import datetime

from knowledge_base import get_all_rules, get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history


# =====================================
# 1. إعدادات التطبيق
# =====================================

st.set_page_config(
    page_title="AutoDoctor | تشخيص أعطال السيارات",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

APP_URL = "https://autodoctor-aok4rjjg3eefdnqvftnhag.streamlit.app/"

init_db()

# =====================================
# 2. التصميم والألوان
# =====================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Cairo', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #08111f 0%, #101d30 55%, #0b1726 100%);
    color: #f1f5f9;
}

[data-testid="stHeader"] {
    background: rgba(8, 17, 31, 0.9);
}

[data-testid="stSidebar"] {
    background: #101d30;
    border-right: 1px solid #26384c;
}

h1, h2, h3, p, label {
    color: #f1f5f9 !important;
}

.hero {
    background: linear-gradient(120deg, #102d42, #123e50);
    border: 1px solid #1c6874;
    border-radius: 22px;
    padding: 30px;
    margin: 10px 0 25px 0;
    text-align: right;
}

.hero-title {
    font-size: 38px;
    font-weight: 800;
    color: #55e6d0;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 17px;
    color: #d1e5ee;
}

.info-card {
    background: #142438;
    border: 1px solid #29445b;
    border-radius: 16px;
    padding: 20px;
    text-align: right;
    min-height: 110px;
}

.info-number {
    color: #55e6d0;
    font-size: 27px;
    font-weight: 800;
}

.info-label {
    color: #cbd5e1;
    font-size: 14px;
}

.result-card {
    background: #142c3c;
    border: 1px solid #247b80;
    border-radius: 18px;
    padding: 24px;
    margin-top: 15px;
    text-align: right;
}

.stButton > button,
.stFormSubmitButton > button,
.stLinkButton > a {
    background: linear-gradient(90deg, #0e9f9a, #25c6b2);
    color: #061722 !important;
    border: none;
    border-radius: 12px;
    font-weight: 800;
    min-height: 45px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #55e6d0;
    color: #061722 !important;
    border: none;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
    background: #172b40;
    border-color: #35516a;
}

[data-testid="stMetric"] {
    background: #142438;
    border: 1px solid #29445b;
    padding: 15px;
    border-radius: 14px;
}

hr {
    border-color: #29445b;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# 3. القائمة الجانبية
# =====================================

with st.sidebar:
    st.markdown("## 🚗 AutoDoctor")
    st.caption("نظام خبير لتشخيص أعطال السيارات")

    st.divider()

    st.markdown("### 🧭 القائمة الرئيسية")
    st.write("🔍 تشخيص الأعطال")
    st.write("📋 سجل التشخيصات")
    st.write("⚙️ قاعدة المعرفة")

    st.divider()

    st.markdown("### 🌐 رابط التطبيق")
    st.link_button("افتح AutoDoctor", APP_URL, use_container_width=True)

    st.caption("الإصدار 2.0")


# =====================================
# 4. الصفحة الرئيسية
# =====================================

st.markdown("""
<div class="hero">
    <div class="hero-title">🚗 AutoDoctor</div>
    <div class="hero-subtitle">
        مرحباً بك في نظام التشخيص الذكي لأعطال السيارات
    </div>
    <p style="color:#b8d7e2;">
        اختر الأعراض الظاهرة على سيارتك للحصول على تشخيص مبدئي
        والحل المقترح ودرجة الخطورة.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================
# 5. إحصائيات النظام
# =====================================

history = get_history()
rules = get_all_rules()
symptoms = get_all_symptoms()

total_diagnoses = len(history)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("📚 قواعد الأعطال", len(rules))

with col2:
    st.metric("🔎 الأعراض المتاحة", len(symptoms))

with col3:
    st.metric("📋 التشخيصات المحفوظة", total_diagnoses)


st.divider()


# =====================================
# 6. تبويبات التطبيق
# =====================================

tab1, tab2, tab3 = st.tabs([
    "🔍 تشخيص عطل جديد",
    "📋 سجل التشخيصات",
    "⚙️ قاعدة المعرفة"
])


# =====================================
# 7. تشخيص عطل جديد
# =====================================

with tab1:

    st.subheader("🔍 تشخيص أعطال السيارة")

    st.write("أدخل بيانات السيارة وحدد الأعراض التي تلاحظها.")

    with st.form("diagnosis_form"):

        col1, col2, col3 = st.columns(3)

        with col1:
            car_make = st.text_input(
                "الشركة المصنعة",
                placeholder="مثال: Toyota"
            )

        with col2:
            car_model = st.text_input(
                "موديل السيارة",
                placeholder="مثال: Corolla"
            )

        with col3:
            car_year = st.text_input(
                "سنة الصنع",
                placeholder="مثال: 2020"
            )

        st.markdown("### 🚨 اختر الأعراض")

        selected_symptoms = st.multiselect(
            "ما الأعراض التي تظهر على السيارة؟",
            options=symptoms,
            help="يمكنك اختيار أكثر من عرض."
        )

        submitted = st.form_submit_button(
            "🔍 ابدأ التشخيص",
            use_container_width=True
        )

    if submitted:

        if not selected_symptoms:
            st.warning("من فضلك اختر عرضاً واحداً على الأقل.")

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
                "selected": selected_symptoms,
                "car_make": car_make,
                "car_model": car_model
            }

            st.success("تم إجراء التشخيص وحفظ النتيجة بنجاح.")

    # عرض آخر نتيجة
    if "last_result" in st.session_state:

        data = st.session_state["last_result"]
        result = data["result"]
        score = data["score"]

        st.divider()
        st.subheader("📋 نتيجة التشخيص")

        st.markdown(
            f"""
            <div class="result-card">
                <h2 style="color:#55e6d0;">
                    🔧 {result['diagnosis']}
                </h2>
                <p><b>🚘 السيارة:</b>
                {data['car_make']} {data['car_model']}</p>
                <p><b>🧠 السبب المحتمل:</b>
                {result.get('cause', 'غير محدد')}</p>
                <p><b>🛠️ الحل المقترح:</b>
                {result['solution']}</p>
                <p><b>⚠️ درجة الخطورة:</b>
                {result['severity']}</p>
                <p><b>🎯 عدد الأعراض المتطابقة:</b> {score}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        matched = [
            symptom for symptom in data["selected"]
            if symptom in result.get("symptoms", [])
        ]

        st.markdown("### الأعراض المتطابقة")

        if matched:
            for symptom in matched:
                st.write(f"✅ {symptom}")
        else:
            st.info("لا توجد أعراض متطابقة مع القاعدة.")

        if result["severity"] == "مرتفعة":
            st.error(
                "⚠️ تحذير: درجة الخطورة مرتفعة. "
                "أوقف السيارة إذا كان ذلك آمناً واستعن بفني متخصص."
            )

        elif result["severity"] == "متوسطة":
            st.warning(
                "يُنصح بفحص السيارة لدى فني متخصص."
            )

        elif result["severity"] == "منخفضة":
            st.info(
                "يُنصح بمتابعة الحالة وفحص السيارة عند الحاجة."
            )

        st.caption(
            "هذا التشخيص مبدئي وتعليمي، ولا يغني عن الفحص الفني المتخصص."
        )


# =====================================
# 8. سجل التشخيصات
# =====================================

with tab2:

    st.subheader("📋 سجل التشخيصات السابقة")

    history = get_history()

    if history:

        rows = []

        for row in history:
            rows.append({
                "رقم": row[0],
                "الشركة": row[1] or "-",
                "الموديل": row[2] or "-",
                "السنة": row[3] or "-",
                "الأعراض": row[4],
                "التشخيص": row[5],
                "الخطورة": row[6],
                "التاريخ": row[7]
            })

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("لا توجد تشخيصات محفوظة حتى الآن.")


# =====================================
# 9. قاعدة المعرفة
# =====================================

with tab3:

    st.subheader("⚙️ قاعدة المعرفة")

    st.write(
        "تحتوي قاعدة المعرفة على مجموعة من القواعد "
        "التي يستخدمها محرك الاستدلال لتحديد الأعطال المحتملة."
    )

    for index, rule in enumerate(rules, start=1):

        with st.expander(
            f"العطل {index}: {rule['fault']}"
        ):

            st.markdown("**الأعراض:**")

            for symptom in rule["symptoms"]:
                st.write(f"• {symptom}")

            st.write("**السبب:**", rule["cause"])
            st.write("**الحل:**", rule["solution"])
            st.write("**الخطورة:**", rule["severity"])


# =====================================
# 10. تذييل الصفحة
# =====================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:20px; color:#9fb6c7;">
    <h3 style="color:#55e6d0;">🚗 AutoDoctor</h3>
    <p>نظام خبير لتشخيص أعطال السيارات</p>
    <p>تم تطوير المشروع باستخدام Python و Streamlit</p>
    <p>© 2026 AutoDoctor</p>
</div>
""", unsafe_allow_html=True)
