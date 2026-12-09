
import streamlit as st
import pandas as pd

from knowledge_base import get_all_rules, get_all_symptoms
from inference_engine import diagnose_all
from database import init_db, save_diagnosis, get_history


# ==========================================
# 1. APP CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AutoDoctor | النظام الذكي",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

APP_URL = "https://autodoctor-aok4rjjg3eefdnqvftnhag.streamlit.app/"

init_db()

rules = get_all_rules()
symptoms = get_all_symptoms()


# ==========================================
# 2. DARK THEME
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'Cairo', sans-serif;
}

.stApp {
    background: #081321;
    color: #f1f5f9;
}

[data-testid="stHeader"] {
    background: #081321;
}

[data-testid="stSidebar"] {
    background: #101e30;
    border-right: 1px solid #263c50;
}

.hero {
    background: linear-gradient(120deg,#10283d,#11505a);
    border: 1px solid #247d82;
    border-radius: 22px;
    padding: 35px;
    text-align: right;
    margin-bottom: 25px;
}

.hero h1 {
    color: #55e6d0;
    font-size: 42px;
    font-weight: 800;
}

.hero p {
    color: #d3e5ee;
    font-size: 17px;
}

.section-title {
    color: #55e6d0;
    font-size: 25px;
    font-weight: 800;
    text-align: right;
}

.result-card {
    background: #13263a;
    border: 1px solid #27616b;
    border-radius: 17px;
    padding: 22px;
    margin: 12px 0;
    text-align: right;
}

.result-card h3 {
    color: #55e6d0;
}

.small-text {
    color: #b6c9d9;
    font-size: 14px;
}

.stButton > button {
    background: linear-gradient(90deg,#0e9f9a,#42d6bf);
    color: #071724 !important;
    font-weight: 800;
    border: none;
    border-radius: 12px;
    min-height: 45px;
}

.stButton > button:hover {
    background: #55e6d0;
    color: #071724 !important;
}

.stFormSubmitButton > button {
    background: linear-gradient(90deg,#0e9f9a,#42d6bf);
    color: #071724 !important;
    font-weight: 800;
    border-radius: 12px;
    min-height: 48px;
}

[data-testid="stMetric"] {
    background: #13263a;
    padding: 16px;
    border: 1px solid #29445c;
    border-radius: 15px;
}

[data-testid="stMetricValue"] {
    color: #55e6d0;
}

div[data-baseweb="select"] > div {
    background: #14283c;
    border-color: #35536a;
}

div[data-baseweb="input"] > div {
    background: #14283c;
    border-color: #35536a;
}

.stTabs [data-baseweb="tab"] {
    color: #d7e7ef;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #55e6d0 !important;
}

hr {
    border-color: #29445c;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 🚗 AutoDoctor")

    st.caption("نظام خبير لتشخيص أعطال السيارات")

    st.divider()

    st.markdown("### 🧭 القائمة")

    st.markdown("""
    🔍 التشخيص الذكي

    📊 لوحة التحكم

    📋 سجل التشخيصات

    ⚙️ قاعدة المعرفة
    """)

    st.divider()

    st.markdown("### 🌐 التطبيق")

    st.link_button(
        "فتح رابط AutoDoctor",
        APP_URL,
        use_container_width=True
    )

    st.divider()

    st.caption("AutoDoctor Pro | 2026")


# ==========================================
# 4. HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🚗 AutoDoctor</h1>
    <p>مرحباً بك في نظام التشخيص الذكي لأعطال السيارات</p>
    <p>
    اكتشف الأعطال المحتملة من خلال تحليل الأعراض
    باستخدام نظام خبير وقاعدة معرفة متخصصة.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 5. DASHBOARD DATA
# ==========================================

history = get_history()

total_diagnoses = len(history)

high_severity = sum(
    1 for row in history if row[6] == "مرتفعة"
)

st.markdown(
    '<div class="section-title">📊 نظرة عامة على النظام</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("قواعد المعرفة", len(rules))
c2.metric("الأعراض", len(symptoms))
c3.metric("التشخيصات", total_diagnoses)
c4.metric("الأعطال مرتفعة الخطورة", high_severity)

st.divider()


# ==========================================
# 6. TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 التشخيص الذكي",
    "📊 الإحصائيات",
    "📋 السجل",
    "⚙️ قاعدة المعرفة"
])


# ==========================================
# 7. SMART DIAGNOSIS
# ==========================================

with tab1:

    st.markdown(
        '<div class="section-title">🔍 تشخيص عطل جديد</div>',
        unsafe_allow_html=True
    )

    st.write("أدخل بيانات السيارة وحدد الأعراض الظاهرة.")

    with st.form("smart_diagnosis_form"):

        col1, col2, col3 = st.columns(3)

        with col1:
            car_make = st.text_input(
                "الشركة المصنعة",
                placeholder="Toyota"
            )

        with col2:
            car_model = st.text_input(
                "موديل السيارة",
                placeholder="Corolla"
            )

        with col3:
            car_year = st.text_input(
                "سنة الصنع",
                placeholder="2020"
            )

        st.markdown("### 🚨 تحديد الأعراض")

        selected_symptoms = st.multiselect(
            "اختار الأعراض التي تظهر على السيارة",
            options=symptoms,
            help="يمكن اختيار أكثر من عرض."
        )

        submitted = st.form_submit_button(
            "🔍 ابدأ التشخيص الذكي",
            use_container_width=True
        )

    if submitted:

        if not selected_symptoms:

            st.warning("من فضلك اختار عرضاً واحداً على الأقل.")

        else:

            results = diagnose_all(selected_symptoms)

            if results:

                best_result = results[0]

                # حفظ أفضل تشخيص في قاعدة البيانات
                save_diagnosis(
                    car_make,
                    car_model,
                    car_year,
                    selected_symptoms,
                    best_result
                )

                st.session_state["diagnosis_results"] = results

                st.session_state["diagnosis_symptoms"] = selected_symptoms

                st.session_state["diagnosis_car"] = (
                    car_make,
                    car_model,
                    car_year
                )

                st.success("تم تحليل الأعراض وحفظ التشخيص بنجاح!")

            else:

                st.warning(
                    "لم يتم العثور على عطل مطابق للأعراض المختارة."
                )

    # عرض النتائج المحفوظة في الجلسة
    if "diagnosis_results" in st.session_state:

        results = st.session_state["diagnosis_results"]

        selected = st.session_state["diagnosis_symptoms"]

        st.divider()

        st.markdown("## 🧠 نتائج التشخيص الذكي")

        st.info(
            f"تم تحليل {len(selected)} عرض "
            f"والعثور على {len(results)} احتمالات محتملة."
        )

        for index, result in enumerate(results, start=1):

            percentage = result.get("percentage", 0)

            st.markdown(
                f"""
                <div class="result-card">
                    <h3>🏆 الاحتمال رقم {index}: {result['diagnosis']}</h3>
                    <p>🎯 نسبة تطابق الأعراض: {percentage}%</p>
                    <p>⚠️ درجة الخطورة: {result['severity']}</p>
                    <p>🔧 الحل المقترح: {result['solution']}</p>
                    <p>🧠 السبب المحتمل: {result.get('cause', 'غير محدد')}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.progress(
                min(max(int(percentage), 0), 100)
            )

            matched = result.get(
                "matched",
                list(set(selected) & set(result.get("symptoms", [])))
            )

            st.write("**الأعراض المتطابقة:**")

            if matched:

                for symptom in matched:
                    st.write(f"✅ {symptom}")

            else:

                st.write("لا توجد أعراض متطابقة.")

            if result["severity"] == "مرتفعة":

                st.error(
                    "تحذير: يُنصح بإيقاف السيارة إذا كان ذلك آمناً "
                    "وفحصها لدى فني متخصص."
                )

            elif result["severity"] == "متوسطة":

                st.warning("يُنصح بفحص السيارة لدى فني متخصص.")

            st.divider()

        st.caption(
            "نسبة التطابق تقيس توافق الأعراض مع قواعد المعرفة "
            "ولا تمثل احتمالية طبية أو فنية مؤكدة لصحة التشخيص."
        )


# ==========================================
# 8. STATISTICS
# ==========================================

with tab2:

    st.markdown(
        '<div class="section-title">📊 إحصائيات النظام</div>',
        unsafe_allow_html=True
    )

    history = get_history()

    if history:

        df = pd.DataFrame(
            history,
            columns=[
                "رقم",
                "الشركة",
                "الموديل",
                "السنة",
                "الأعراض",
                "التشخيص",
                "الخطورة",
                "التاريخ"
            ]
        )

        severity_counts = (
            df["الخطورة"]
            .value_counts()
            .rename_axis("درجة الخطورة")
            .reset_index(name="عدد الحالات")
        )

        st.markdown("### توزيع الأعطال حسب الخطورة")

        st.bar_chart(
            severity_counts.set_index("درجة الخطورة")
        )

        diagnosis_counts = (
            df["التشخيص"]
            .value_counts()
            .rename_axis("العطل")
            .reset_index(name="عدد مرات الظهور")
        )

        st.markdown("### أكثر الأعطال تكراراً")

        st.bar_chart(
            diagnosis_counts.set_index("العطل")
        )

    else:

        st.info("ستظهر الإحصائيات بعد تسجيل أول تشخيص.")


# ==========================================
# 9. DIAGNOSIS HISTORY
# ==========================================

with tab3:

    st.markdown(
        '<div class="section-title">📋 سجل التشخيصات</div>',
        unsafe_allow_html=True
    )

    history = get_history()

    if history:

        df = pd.DataFrame(
            history,
            columns=[
                "رقم",
                "الشركة",
                "الموديل",
                "السنة",
                "الأعراض",
                "التشخيص",
                "الخطورة",
                "التاريخ"
            ]
        )

        search = st.text_input(
            "🔎 ابحث عن تشخيص أو سيارة"
        )

        if search:

            mask = df.astype(str).apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            df = df[mask]

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "📥 تحميل سجل التشخيصات CSV",
            data=csv,
            file_name="AutoDoctor_History.csv",
            mime="text/csv"
        )

    else:

        st.info("لا توجد تشخيصات محفوظة حتى الآن.")


# ==========================================
# 10. KNOWLEDGE BASE
# ==========================================

with tab4:

    st.markdown(
        '<div class="section-title">⚙️ قاعدة المعرفة</div>',
        unsafe_allow_html=True
    )

    st.write(
        "تحتوي قاعدة المعرفة على القواعد المستخدمة "
        "في تحليل الأعراض وتحديد الأعطال المحتملة."
    )

    for index, rule in enumerate(rules, start=1):

        with st.expander(
            f"🔧 القاعدة {index}: {rule['fault']}"
        ):

            st.markdown("**الأعراض المرتبطة:**")

            for symptom in rule["symptoms"]:

                st.write(f"• {symptom}")

            st.write("**السبب المحتمل:**", rule["cause"])

            st.write("**الحل المقترح:**", rule["solution"])

            st.write("**درجة الخطورة:**", rule["severity"])

    st.divider()

    st.metric("إجمالي قواعد المعرفة", len(rules))


# ==========================================
# 11. FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="
text-align:center;
padding:25px;
background:#101e30;
border-radius:18px;
border:1px solid #29445c;
">

<h2 style="color:#55e6d0;">🚗 AutoDoctor</h2>

<p style="color:#cbd5e1;">
النظام الخبير لتشخيص أعطال السيارات
</p>

<p style="color:#8fa9bb;">
Powered by Python | Streamlit | SQLite
</p>

<p style="color:#8fa9bb;">
© 2026 AutoDoctor Project
</p>

</div>
""", unsafe_allow_html=True)
