import streamlit as st
import pandas as pd
from datetime import date

from knowledge_base import get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history


# ==========================================
# AUTODOCTOR PRO - PROFESSIONAL EDITION
# ==========================================

st.set_page_config(
    page_title="AutoDoctor Pro",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()


# ==========================================
# PREMIUM UI DESIGN
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root {
    --cyan: #00E5FF;
    --teal: #00FFC3;
    --navy: #020817;
    --panel: #0B1628;
    --border: #123B5A;
    --text: #EAF6FF;
}

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 15% 10%, #0A2D50 0%, transparent 35%),
        radial-gradient(circle at 90% 0%, #073A46 0%, transparent 30%),
        linear-gradient(135deg, #020817, #061426, #020817);
    color: var(--text);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061426, #020817);
    border-right: 1px solid #123B5A;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3, p, label {
    direction: rtl;
    text-align: right;
}

h1, h2, h3 {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

/* HERO HEADER */

.hero {
    padding: 30px;
    border-radius: 24px;
    margin-bottom: 25px;
    background: linear-gradient(120deg, #061426, #073B5B, #061426);
    border: 1px solid #00A8D6;
    box-shadow: 0 0 30px #00D9FF15;
}

.hero h1 {
    font-size: 2.8rem;
    margin: 0;
}

.hero h1 span {
    color: var(--cyan);
}

.hero p {
    color: #B9DDED;
    font-size: 1rem;
}

/* DASHBOARD CARDS */

.metric {
    background: linear-gradient(145deg, #10233B, #071426);
    border: 1px solid #145078;
    border-radius: 20px;
    padding: 22px;
    min-height: 125px;
    box-shadow: 0 8px 25px #00000030;
    transition: all 0.3s ease;
}

.metric:hover {
    border-color: var(--cyan);
    box-shadow: 0 0 20px #00D9FF25;
    transform: translateY(-3px);
}

.metric .label {
    color: #B8D7EB;
    font-size: 0.95rem;
}

.metric .value {
    color: #FFFFFF;
    font-size: 2.3rem;
    font-weight: 800;
}

.metric .value.cyan {
    color: var(--cyan);
}

.metric .value.teal {
    color: var(--teal);
}

.metric .value.warn {
    color: #FFB547;
}

/* CONTENT PANELS */

.panel {
    background: linear-gradient(145deg, #0B1D32, #061426);
    border: 1px solid #164A6D;
    border-radius: 20px;
    padding: 24px;
    margin: 15px 0;
    box-shadow: 0 6px 25px #00000020;
}

.panel h3 {
    color: var(--cyan) !important;
}

/* FORM */

div[data-testid="stForm"] {
    background: linear-gradient(145deg, #0B1D32, #061426);
    border: 1px solid #17618C;
    border-radius: 22px;
    padding: 25px;
}

.stTextInput input,
.stNumberInput input {
    background: #10243B !important;
    color: white !important;
    border: 1px solid #24577C !important;
    border-radius: 12px !important;
}

.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background: #10243B !important;
    color: white !important;
    border: 1px solid #24577C !important;
    border-radius: 12px !important;
}

.stMultiSelect span[data-baseweb="tag"] {
    background: #007B9B !important;
    color: white !important;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #00C8F0, #00FFC3) !important;
    color: #021421 !important;
    border: none !important;
    border-radius: 13px !important;
    min-height: 48px;
    font-weight: 800 !important;
    width: 100%;
    box-shadow: 0 0 18px #00E5FF20;
    transition: all 0.3s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    box-shadow: 0 0 25px #00E5FF50;
    transform: translateY(-2px);
}

/* TABLES */

div[data-testid="stDataFrame"] {
    border: 1px solid #164A6D;
    border-radius: 15px;
    overflow: hidden;
}

.stRadio label {
    color: #D8EDF9 !important;
}

hr {
    border-color: #164263 !important;
}

[data-testid="stAlert"] {
    direction: rtl;
}

footer {
    visibility: hidden;
}

/* BRAND */

.brand {
    text-align: center;
    padding: 20px 0;
    border-bottom: 1px solid #164A6D;
    margin-bottom: 20px;
}

.brand .logo {
    font-size: 3.5rem;
}

.brand .word {
    font-size: 1.9rem;
    font-weight: 800;
    color: white;
    direction: ltr;
    text-align: center;
}

.brand .word span {
    color: var(--cyan);
}

.brand .caption {
    color: #A9C8DE;
    text-align: center;
    font-size: 0.8rem;
    direction: ltr;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# DATA
# ==========================================

def load_history():
    rows = get_history()

    columns = [
        "ID",
        "ماركة السيارة",
        "موديل السيارة",
        "سنة الصنع",
        "الأعراض",
        "التشخيص",
        "درجة الخطورة",
        "التاريخ"
    ]

    if rows:
        return pd.DataFrame(rows, columns=columns)

    return pd.DataFrame(columns=columns)


history_df = load_history()
symptoms_list = get_all_symptoms() or []


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div class="brand">
        <div class="logo">🚘</div>
        <div class="word">Auto<span>Doctor</span></div>
        <div class="caption">PRO • EXPERT CAR DIAGNOSIS</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### القائمة الرئيسية")

    page = st.radio(
        "اختاري الصفحة",
        [
            "Dashboard",
            "تشخيص الأعطال",
            "سجل التشخيصات",
            "الصيانة الوقائية",
            "عن المشروع"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("""
    <div style="text-align:center;color:#91B8D2;font-size:.8rem">
        MARIAM'S PROJECT
    </div>
    <div style="text-align:center;color:#D8EDF9;font-weight:700">
        AutoDoctor Pro © 2026
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🚗 Auto<span>Doctor Pro</span></h1>
    <p>
        النظام الخبير الذكي للتشخيص المبدئي لأعطال السيارات.
        تحليل الأعراض وتقييم الأسباب والحلول المقترحة.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    total_diagnoses = len(history_df)
    total_symptoms = len(symptoms_list)

    high_count = 0

    if not history_df.empty:
        if "درجة الخطورة" in history_df.columns:
            high_count = int(
                history_df["درجة الخطورة"]
                .astype(str)
                .str.contains("عالية|High", case=False, na=False)
                .sum()
            )

    col1, col2, col3 = st.columns(3)

    cards = [
        (col1, "إجمالي التشخيصات", total_diagnoses, "📋", "cyan"),
        (col2, "الأعراض في قاعدة المعرفة", total_symptoms, "🚘", "teal"),
        (col3, "حالات الخطورة العالية", high_count, "⚠️", "warn")
    ]

    for col, label, value, emoji, color in cards:

        with col:

            st.markdown(
                f"""
                <div class="metric">
                    <div class="label">{emoji} {label}</div>
                    <div class="value {color}">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("## 📊 تحليل التشخيصات")

    if not history_df.empty:

        diagnosis_counts = history_df["التشخيص"].value_counts()

        st.bar_chart(diagnosis_counts)

        st.markdown("### 📚 أحدث التشخيصات")

        st.dataframe(
            history_df.tail(5),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("لا توجد تشخيصات مسجلة حتى الآن.")


# ==========================================
# DIAGNOSIS
# ==========================================

elif page == "تشخيص الأعطال":

    st.markdown("## 🔧 تشخيص عطل السيارة")

    with st.form("diagnosis_form"):

        col1, col2, col3 = st.columns(3)

        with col1:

            car_make = st.selectbox(
                "ماركة السيارة",
                [
                    "Toyota",
                    "Hyundai",
                    "BMW",
                    "Mercedes",
                    "Kia",
                    "Nissan",
                    "Chevrolet",
                    "Other"
                ]
            )

        with col2:

            car_model = st.text_input(
                "موديل السيارة",
                placeholder="مثال: Corolla"
            )

        with col3:

            car_year = st.number_input(
                "سنة الصنع",
                min_value=1980,
                max_value=date.today().year,
                value=2020,
                step=1
            )

        selected_symptoms = st.multiselect(
            "اختاري الأعراض التي تظهر على السيارة",
            symptoms_list,
            placeholder="حددي عرضًا واحدًا أو أكثر..."
        )

        submitted = st.form_submit_button(
            "🔍 ابدئي التشخيص الذكي",
            use_container_width=True
        )

    if submitted:

        if not selected_symptoms:

            st.warning("من فضلك اختاري عرضًا واحدًا على الأقل.")

        else:

            result, score = diagnose(selected_symptoms)

            if result:

                save_diagnosis(
                    car_make,
                    car_model,
                    int(car_year),
                    selected_symptoms,
                    result
                )

                st.session_state["last_result"] = {
                    "car_make": car_make,
                    "car_model": car_model,
                    "car_year": int(car_year),
                    "symptoms": selected_symptoms,
                    "result": result,
                    "score": score
                }

                st.success("تم حفظ التشخيص بنجاح.")

            else:

                st.info(
                    "لم يتم العثور على تشخيص مناسب. "
                    "جرّبي اختيار أعراض إضافية."
                )

    last = st.session_state.get("last_result")

    if last:

        result = last["result"]

        diagnosis = result.get("diagnosis", "غير محدد")
        cause = result.get("cause", "غير محدد")
        solution = result.get("solution", "راجعي فنيًا متخصصًا")
        severity = result.get("severity", "متوسطة")
        score = last.get("score", 0)

        st.markdown("## 📊 نتيجة التشخيص")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.markdown(
                f"""
                <div class="metric">
                    <div class="label">🩺 التشخيص المحتمل</div>
                    <div class="value cyan" style="font-size:1.4rem">
                        {diagnosis}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:

            st.markdown(
                f"""
                <div class="metric">
                    <div class="label">🛠️ السبب المحتمل</div>
                    <div style="color:white;font-weight:700;margin-top:10px">
                        {cause}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col3:

            st.markdown(
                f"""
                <div class="metric">
                    <div class="label">🚨 درجة الخطورة</div>
                    <div class="value warn" style="font-size:1.5rem">
                        {severity}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown(
            f"""
            <div class="panel">
                <h3>💡 الحل المقترح</h3>
                <p style="color:#D9EDF8">{solution}</p>
                <hr>
                <p>
                    <b>نسبة تطابق الأعراض:</b>
                    <span style="color:#00E5FF;font-weight:800">
                        {score}%
                    </span>
                </p>
                <p style="color:#A9C8DE;font-size:.87rem">
                    التشخيص تقديري مبدئي ولا يغني عن الفحص لدى فني متخصص.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("### الأعراض المحددة")

        st.write("، ".join(last["symptoms"]))


# ==========================================
# HISTORY
# ==========================================

elif page == "سجل التشخيصات":

    st.markdown("## 📚 سجل التشخيصات السابقة")

    if history_df.empty:

        st.info("لا توجد سجلات حتى الآن.")

    else:

        search = st.text_input(
            "🔎 ابحثي بالسيارة أو التشخيص"
        )

        filtered = history_df.copy()

        if search:

            mask = filtered.astype(str).apply(
                lambda col: col.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            filtered = filtered[mask]

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ تصدير السجل CSV",
            filtered.to_csv(index=False).encode("utf-8-sig"),
            "AutoDoctor_History.csv",
            "text/csv"
        )

        st.markdown("## 📈 تحليل الأعطال المتكررة")

        if not filtered.empty:

            st.bar_chart(
                filtered["التشخيص"].value_counts()
            )


# ==========================================
# PREVENTIVE MAINTENANCE
# ==========================================

elif page == "الصيانة الوقائية":

    st.markdown("## 🧰 مركز الصيانة الوقائية")

    st.markdown("""
    <div class="panel">
        <p style="color:#CDE8F8">
            إرشادات عامة للمحافظة على السيارة.
            اتبعي دائمًا دليل الشركة المصنعة لتحديد جدول الصيانة.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tips = [
        (
            "🛢️ زيت المحرك",
            "افحصي مستوى الزيت وغيّريه وفق جدول الشركة المصنعة."
        ),
        (
            "🌬️ فلتر الهواء",
            "افحصي الفلتر دوريًا واستبدليه عند الاتساخ."
        ),
        (
            "🛑 الفرامل",
            "أي تغير في أداء الفرامل يحتاج إلى فحص متخصص."
        ),
        (
            "🔋 البطارية",
            "راقبي ضعف التشغيل ونظافة أقطاب البطارية."
        ),
        (
            "🌡️ نظام التبريد",
            "راقبي مؤشر الحرارة ولا تفتحي غطاء الردياتير وهو ساخن."
        ),
        (
            "🛞 الإطارات",
            "راجعي ضغط الهواء وحالة الإطارات بانتظام."
        )
    ]

    for title, description in tips:

        st.markdown(
            f"""
            <div class="panel">
                <h3>{title}</h3>
                <p style="color:#CDE8F8">{description}</p>
            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "عن المشروع":

    st.markdown("## ℹ️ عن AutoDoctor Pro")

    st.markdown("""
    <div class="panel">

        <h3>نبذة عن المشروع</h3>

        <p style="color:#D9EDF8">
            AutoDoctor Pro هو نظام خبير تعليمي للتشخيص المبدئي
            لأعطال السيارات اعتمادًا على الأعراض وقاعدة المعرفة.
        </p>

        <h3>أهداف المشروع</h3>

        <ul>
            <li>استنتاج الأسباب المحتملة للأعطال.</li>
            <li>تقديم حلول أولية وإرشادات آمنة.</li>
            <li>حفظ التشخيصات السابقة وتحليلها.</li>
            <li>تطبيق مفهوم الأنظمة الخبيرة في مجال السيارات.</li>
        </ul>

        <h3>التقنيات المستخدمة</h3>

        <p>
            Python • Streamlit • SQLite • Rule-Based Expert System
        </p>

        <h3>إعداد المشروع</h3>

        <p>AutoDoctor Pro © 2026</p>

        <p style="color:#A9C8DE">
            النظام لا يغني عن الفحص الفعلي لدى فني متخصص.
        </p>

    </div>
    """, unsafe_allow_html=True)
