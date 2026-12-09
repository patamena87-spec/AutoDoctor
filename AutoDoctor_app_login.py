
import streamlit as st
import pandas as pd
import csv
import io
from datetime import datetime

from knowledge_base import get_all_rules, get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history
from auth import init_users_db, register_user, login_user


st.set_page_config(
    page_title="AutoDoctor | Smart Car Diagnosis",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()
init_users_db()

APP_URL = "https://autodoctor-aok4rjjg3eefdnqvftnhag.streamlit.app/"
rules = get_all_rules()
symptoms = get_all_symptoms()

# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b1220;
    --panel: #121f33;
    --panel2: #192b43;
    --border: #263b55;
    --teal: #20c7b5;
    --white: #f4f7fb;
    --muted: #a8b7ca;
}

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif !important;
}

.stApp {
    background: var(--bg);
    color: var(--white);
}

[data-testid="stHeader"] {
    background: rgba(11,18,32,0.95);
}

[data-testid="stSidebar"] {
    background: #101c2e;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: #eaf2fa !important;
    font-family: 'Cairo', sans-serif !important;
}

h1, h2, h3, h4 {
    color: #f7fbff !important;
    font-weight: 800 !important;
}

p, span, label, li, small {
    color: #dce6f2;
}

.stMarkdown, .stCaption {
    color: #dce6f2 !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #192b43, #132238);
    border: 1px solid #2b4561;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(0,0,0,.18);
}

[data-testid="stMetricLabel"] {
    color: #a8bfd3 !important;
}

[data-testid="stMetricValue"] {
    color: #20c7b5 !important;
    font-weight: 800;
}

.stTextInput label,
.stSelectbox label,
.stMultiSelect label,
.stNumberInput label,
.stRadio label {
    color: #eaf2fa !important;
    font-weight: 700 !important;
}

.stTextInput input,
.stNumberInput input {
    background: #f5f8fc !important;
    color: #14243a !important;
    border-radius: 10px !important;
    border: 1px solid #cbd5e1 !important;
}

.stTextInput input::placeholder {
    color: #64748b !important;
}

[data-baseweb="select"] > div {
    background: #f5f8fc !important;
    color: #14243a !important;
    border-radius: 10px !important;
}

[data-baseweb="select"] * {
    color: #14243a !important;
}

[data-testid="stMultiSelect"] span {
    color: #14243a !important;
}

.stButton button,
.stFormSubmitButton button,
.stDownloadButton button,
.stLinkButton a {
    background: linear-gradient(100deg, #12a99c, #20c7b5) !important;
    color: #071827 !important;
    border: none !important;
    border-radius: 11px !important;
    font-family: 'Cairo', sans-serif !important;
    font-weight: 800 !important;
    padding: 10px 18px !important;
    transition: .2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background: #51e1d1 !important;
    transform: translateY(-2px);
    box-shadow: 0 5px 18px rgba(32,199,181,.25);
}

div[data-testid="stForm"] {
    background: #132238;
    border: 1px solid #304762;
    border-radius: 18px;
    padding: 24px;
}

div[data-testid="stExpander"] {
    background: #14243a;
    border: 1px solid #2a415c;
    border-radius: 13px;
}

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p {
    color: #f4f7fb !important;
    font-weight: 700;
}

.stTabs [data-baseweb="tab"] {
    color: #dce6f2 !important;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #20c7b5 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #2b4561;
    border-radius: 12px;
}

hr {
    border-color: #30445e !important;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

.hero {
    background: linear-gradient(115deg, #142b43, #123b48);
    border: 1px solid #2c6470;
    border-radius: 20px;
    padding: 28px;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
    margin-bottom: 8px;
}

.hero p {
    color: #b9d9df !important;
    font-size: 16px;
}

.section-card {
    background: #14243a;
    border: 1px solid #2b4561;
    padding: 20px;
    border-radius: 16px;
    margin: 10px 0;
}

.result-title {
    color: #20c7b5;
    font-size: 25px;
    font-weight: 800;
}

.muted {
    color: #a8b7ca;
    font-size: 13px;
}

.footer {
    text-align: center;
    color: #8398ad;
    padding: 25px 0 5px 0;
}
</style>
""", unsafe_allow_html=True)



# ---------------- AUTHENTICATION ----------------

if "authenticated_user" not in st.session_state:
    st.session_state["authenticated_user"] = None

if not st.session_state["authenticated_user"]:
    st.markdown("""
    <style>
    [data-testid="stSidebar"] {display:none;}
    .block-container {max-width: 1050px; padding-top: 2rem;}
    .login-shell {
        background: linear-gradient(135deg, rgba(13,29,48,.98), rgba(13,57,68,.96));
        border: 1px solid #28616b;
        border-radius: 26px;
        padding: 34px;
        box-shadow: 0 18px 55px rgba(0,0,0,.30);
    }
    .login-brand {font-size: 42px; font-weight: 800; color: #20c7b5; text-align:center;}
    .login-sub {color:#c5d7e5; text-align:center; font-size:15px; margin-bottom:18px;}
    .login-car {
        min-height: 230px; display:flex; align-items:center; justify-content:center;
        border-radius:20px; margin-bottom:18px;
        background: radial-gradient(ellipse at center, rgba(32,199,181,.25), transparent 58%),
                    linear-gradient(135deg,#102238,#173b4b);
        border:1px solid #2a6470;
        font-size:100px;
    }
    </style>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown("""
        <div class="login-shell">
            <div class="login-brand">🚗 AutoDoctor</div>
            <div class="login-sub">SMART CAR DIAGNOSIS SYSTEM</div>
            <div class="login-car">🏎️</div>
            <h2 style="text-align:center;color:#f4f7fb">Your car, our care.</h2>
            <p style="text-align:center;color:#c5d7e5">
                Intelligent diagnosis. Clear answers. Safer journeys.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align:center'>Welcome Back</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;color:#a8b7ca'>Sign in or create your account</p>", unsafe_allow_html=True)

        login_tab, register_tab = st.tabs(["Login", "Create Account"])

        with login_tab:
            with st.form("login_form", clear_on_submit=False):
                login_email = st.text_input("Email Address", placeholder="name@example.com")
                login_password = st.text_input("Password", type="password", placeholder="Enter your password")
                login_submit = st.form_submit_button("Sign In", type="primary", use_container_width=True)

            if login_submit:
                success, user = login_user(login_email, login_password)
                if success:
                    st.session_state["authenticated_user"] = user
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Incorrect email or password.")

            with st.expander("Forgot Password?"):
                st.info("For account security, password recovery must be handled by the project administrator. Please contact the administrator to reset your password.")

        with register_tab:
            with st.form("register_form", clear_on_submit=True):
                new_name = st.text_input("Full Name", placeholder="Your name")
                new_email = st.text_input("Email Address", placeholder="name@example.com")
                new_password = st.text_input("Password", type="password", placeholder="At least 8 characters")
                confirm_password = st.text_input("Confirm Password", type="password")
                register_submit = st.form_submit_button("Create Account", type="primary", use_container_width=True)

            if register_submit:
                if new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success, message = register_user(new_name, new_email, new_password)
                    if success:
                        st.success(message + " You can now sign in.")
                    else:
                        st.error(message)

    st.stop()




# ---------------- HELPERS ----------------

def get_history_data():
    rows = get_history()

    columns = [
        "رقم التشخيص",
        "الشركة",
        "الموديل",
        "السنة",
        "الأعراض",
        "التشخيص",
        "الخطورة",
        "التاريخ"
    ]

    return pd.DataFrame(rows, columns=columns)


def get_ranked_results(selected):
    results = []

    for rule in rules:
        matched = [
            symptom for symptom in rule["symptoms"]
            if symptom in selected
        ]

        if not matched:
            continue

        percentage = len(matched) / len(rule["symptoms"]) * 100

        results.append({
            "diagnosis": rule["fault"],
            "cause": rule["cause"],
            "solution": rule["solution"],
            "severity": rule["severity"],
            "matched": matched,
            "percentage": round(percentage, 1)
        })

    results.sort(
        key=lambda x: (x["percentage"], len(x["matched"])),
        reverse=True
    )

    return results[:3]


def severity_color(value):
    if value == "مرتفعة":
        return "#ff5b67"
    if value == "متوسطة":
        return "#ffb84d"
    if value == "منخفضة":
        return "#20c7b5"
    return "#a8b7ca"


def show_result_card(result, number=None):
    severity = result["severity"]
    color = severity_color(severity)

    title = result["diagnosis"]

    if number:
        title = f"{number}. {title}"

    st.markdown(
        f"""
        <div class="section-card">
            <div style="color:#20c7b5;font-size:13px;font-weight:700">
                نتيجة التشخيص
            </div>
            <div class="result-title">{title}</div>
            <div style="margin-top:12px">
                <span style="color:#a8b7ca">درجة الخطورة:</span>
                <span style="color:{color};font-weight:800">{severity}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**السبب المحتمل**")
        st.info(result.get("cause", "غير محدد"))

    with col2:
        st.markdown("**الحل المقترح**")
        st.success(result["solution"])


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center;padding:12px 0 20px">
            <div style="font-size:48px">🚗</div>
            <div style="font-size:25px;font-weight:800;color:#20c7b5">
                AutoDoctor
            </div>
            <div style="color:#a8b7ca;font-size:12px">
                SMART CAR DIAGNOSIS
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"<div style='text-align:center;color:#dce6f2;font-size:13px'>"
        f"مرحباً، {st.session_state['authenticated_user']['name']}</div>",
        unsafe_allow_html=True
    )
    if st.button("تسجيل الخروج", use_container_width=True):
        st.session_state["authenticated_user"] = None
        st.rerun()

    st.divider()

    page = st.radio(
        "القائمة الرئيسية",
        [
            "الرئيسية",
            "تشخيص الأعطال",
            "الإحصائيات",
            "سجل التشخيصات",
            "قاعدة المعرفة",
            "نصائح الصيانة"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown(
        """
        <div style="text-align:center;color:#a8b7ca;font-size:12px">
            MARIAM'S PROJECT
        </div>
        """,
        unsafe_allow_html=True
    )

    st.link_button("🌐 فتح التطبيق المنشور", APP_URL)

    st.markdown(
        """
        <div class="footer">
            AutoDoctor © 2026
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------- HOME ----------------

if page == "الرئيسية":

    history = get_history()
    total = len(history)

    high = sum(1 for row in history if row[6] == "مرتفعة")
    medium = sum(1 for row in history if row[6] == "متوسطة")
    low = sum(1 for row in history if row[6] == "منخفضة")

    st.markdown(
        """
        <div class="hero">
            <h1>🚗 AutoDoctor</h1>
            <p>نظام خبير ذكي لمساعدتك في اكتشاف أعطال السيارات
            وتحليل الأعراض وتقديم الحلول المقترحة.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("نظرة عامة على النظام")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("قواعد المعرفة", len(rules), "قواعد الأعطال")
    c2.metric("الأعراض المتاحة", len(symptoms), "عرض مختلف")
    c3.metric("إجمالي التشخيصات", total, "تشخيص محفوظ")
    c4.metric("خطورة مرتفعة", high, "حالات مسجلة")

    st.divider()

    st.subheader("ابدئي من هنا")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="section-card">
                <div style="font-size:35px">🔍</div>
                <h3>تشخيص الأعطال</h3>
                <p>اختاري أعراض السيارة للحصول على الأعطال المحتملة والحلول.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button("ابدئي التشخيص", use_container_width=True):
            st.session_state["page"] = "تشخيص الأعطال"
            st.rerun()

    with col2:
        st.markdown(
            """
            <div class="section-card">
                <div style="font-size:35px">📊</div>
                <h3>تحليل البيانات</h3>
                <p>تابعي التشخيصات السابقة والإحصائيات ودرجات الخطورة.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button("عرض الإحصائيات", use_container_width=True):
            st.session_state["page"] = "الإحصائيات"
            st.rerun()

    st.subheader("آخر التشخيصات")

    if history:
        df = get_history_data()
        st.dataframe(
            df.head(5),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("لا توجد تشخيصات سابقة حتى الآن.")


# ---------------- DIAGNOSIS ----------------

elif page == "تشخيص الأعطال":

    st.markdown(
        """
        <div class="hero">
            <h1>🔍 تشخيص أعطال السيارات</h1>
            <p>أدخلي بيانات السيارة واختاري الأعراض الظاهرة للحصول على تشخيص مبدئي.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("diagnosis_form"):

        st.subheader("بيانات السيارة")

        c1, c2, c3 = st.columns(3)

        with c1:
            car_make = st.text_input(
                "الشركة المصنعة",
                placeholder="Toyota"
            )

        with c2:
            car_model = st.text_input(
                "موديل السيارة",
                placeholder="Corolla"
            )

        with c3:
            car_year = st.text_input(
                "سنة الصنع",
                placeholder="2018"
            )

        st.divider()

        st.subheader("الأعراض")

        selected_symptoms = st.multiselect(
            "اختاري كل الأعراض التي تلاحظينها",
            options=symptoms,
            help="يمكن اختيار أكثر من عرض."
        )

        submitted = st.form_submit_button(
            "🔍 تشخيص العطل الآن",
            use_container_width=True
        )

    if submitted:

        if not selected_symptoms:
            st.warning("من فضلك اختاري عرضًا واحدًا على الأقل.")

        else:
            result, score = diagnose(selected_symptoms)

            save_diagnosis(
                car_make,
                car_model,
                car_year,
                selected_symptoms,
                result
            )

            ranked_results = get_ranked_results(selected_symptoms)

            st.session_state["last_diagnosis"] = {
                "car_make": car_make,
                "car_model": car_model,
                "car_year": car_year,
                "selected_symptoms": selected_symptoms,
                "result": result,
                "score": score,
                "ranked_results": ranked_results,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            st.success("تم التشخيص وحفظ النتيجة بنجاح!")

    if "last_diagnosis" in st.session_state:

        data = st.session_state["last_diagnosis"]
        result = data["result"]

        st.divider()
        st.subheader("📋 تقرير التشخيص")

        show_result_card(result)

        st.markdown("**الأعراض التي تم اختيارها**")

        for symptom in data["selected_symptoms"]:
            st.markdown(f"- {symptom}")

        if result["severity"] == "مرتفعة":
            st.error(
                "تنبيه: قد تكون المشكلة خطيرة. "
                "أوقفي استخدام السيارة إذا كان ذلك آمنًا واطلبي فحصًا متخصصًا."
            )
        else:
            st.info(
                "هذا التشخيص مبدئي ويحتاج إلى تأكيد بالفحص الفني."
            )

        st.divider()
        st.subheader("🔎 احتمالات الأعطال الأخرى")

        if data["ranked_results"]:

            for index, item in enumerate(
                data["ranked_results"],
                start=1
            ):
                with st.expander(
                    f"{index}. {item['diagnosis']} — {item['percentage']}% تطابق"
                ):
                    show_result_card(item)
                    st.progress(item["percentage"] / 100)
                    st.caption(
                        "الأعراض المتطابقة: "
                        + "، ".join(item["matched"])
                    )

        report = f"""
AUTODOCTOR - CAR DIAGNOSIS REPORT
=================================

بيانات السيارة
الشركة: {data['car_make']}
الموديل: {data['car_model']}
سنة الصنع: {data['car_year']}

الأعراض:
{chr(10).join(data['selected_symptoms'])}

التشخيص:
{result['diagnosis']}

السبب:
{result.get('cause', 'غير محدد')}

الحل:
{result['solution']}

درجة الخطورة:
{result['severity']}

تاريخ التقرير:
{data['date']}

هذا تشخيص مبدئي تعليمي وليس بديلًا عن الفحص الفني.
"""

        st.download_button(
            "📥 تحميل تقرير التشخيص",
            data="\ufeff" + report,
            file_name="AutoDoctor_Report.txt",
            mime="text/plain",
            use_container_width=True
        )


# ---------------- STATISTICS ----------------

elif page == "الإحصائيات":

    st.markdown(
        """
        <div class="hero">
            <h1>📊 لوحة الإحصائيات</h1>
            <p>تحليل بيانات التشخيصات المسجلة في النظام.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    history = get_history()

    high = sum(1 for row in history if row[6] == "مرتفعة")
    medium = sum(1 for row in history if row[6] == "متوسطة")
    low = sum(1 for row in history if row[6] == "منخفضة")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("كل التشخيصات", len(history))
    c2.metric("مرتفعة الخطورة", high)
    c3.metric("متوسطة الخطورة", medium)
    c4.metric("منخفضة الخطورة", low)

    if history:

        st.divider()
        st.subheader("توزيع درجات الخطورة")

        chart_df = pd.DataFrame({
            "درجة الخطورة": ["مرتفعة", "متوسطة", "منخفضة"],
            "عدد الحالات": [high, medium, low]
        })

        st.bar_chart(
            chart_df,
            x="درجة الخطورة",
            y="عدد الحالات"
        )

        st.subheader("التشخيصات الأخيرة")

        df = get_history_data()
        st.dataframe(df, use_container_width=True, hide_index=True)

    else:
        st.info("لا توجد بيانات كافية لعرض الإحصائيات.")


# ---------------- HISTORY ----------------

elif page == "سجل التشخيصات":

    st.markdown(
        """
        <div class="hero">
            <h1>🗂️ سجل التشخيصات</h1>
            <p>عرض وبحث وتحميل جميع التشخيصات المحفوظة.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    df = get_history_data()

    if not df.empty:

        search = st.text_input(
            "🔎 البحث في السجل",
            placeholder="اكتبي اسم السيارة أو العطل..."
        )

        if search:
            mask = df.astype(str).apply(
                lambda col: col.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            filtered_df = df[mask]
        else:
            filtered_df = df

        st.metric("عدد النتائج", len(filtered_df))

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        csv_buffer = io.StringIO()
        writer = csv.writer(csv_buffer)

        writer.writerow(df.columns.tolist())
        writer.writerows(filtered_df.values.tolist())

        st.download_button(
            "📥 تحميل السجل بصيغة CSV",
            data="\ufeff" + csv_buffer.getvalue(),
            file_name="AutoDoctor_History.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info("لا توجد تشخيصات محفوظة حتى الآن.")


# ---------------- KNOWLEDGE BASE ----------------

elif page == "قاعدة المعرفة":

    st.markdown(
        """
        <div class="hero">
            <h1>🧠 قاعدة المعرفة</h1>
            <p>مجموعة القواعد التي يعتمد عليها النظام في تشخيص الأعطال.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_severity = st.selectbox(
        "تصفية حسب درجة الخطورة",
        ["الكل", "مرتفعة", "متوسطة", "منخفضة"]
    )

    search_fault = st.text_input(
        "البحث عن عطل",
        placeholder="اكتبي اسم العطل..."
    )

    visible_rules = rules

    if selected_severity != "الكل":
        visible_rules = [
            rule for rule in visible_rules
            if rule["severity"] == selected_severity
        ]

    if search_fault:
        visible_rules = [
            rule for rule in visible_rules
            if search_fault.lower() in rule["fault"].lower()
        ]

    st.write(f"عدد القواعد: {len(visible_rules)}")

    for index, rule in enumerate(visible_rules, start=1):

        with st.expander(
            f"{index}. {rule['fault']} | {rule['severity']}"
        ):

            st.markdown("**الأعراض المرتبطة**")

            for symptom in rule["symptoms"]:
                st.write("• " + symptom)

            st.markdown("**السبب المحتمل**")
            st.info(rule["cause"])

            st.markdown("**الحل المقترح**")
            st.success(rule["solution"])


# ---------------- MAINTENANCE ----------------

elif page == "نصائح الصيانة":

    st.markdown(
        """
        <div class="hero">
            <h1>🛠️ نصائح الصيانة</h1>
            <p>إرشادات عامة تساعدك على الاهتمام بسيارتك.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    tips = [
        (
            "🔋 البطارية",
            "افحصي أقطاب البطارية والتوصيلات وتابعي حالة الشحن."
        ),
        (
            "🌡️ نظام التبريد",
            "راقبي مستوى سائل التبريد، ولا تفتحي غطاء الردياتير والمحرك ساخن."
        ),
        (
            "🛑 الفرامل",
            "افحصي الفرامل فورًا عند ملاحظة ضعف في الأداء أو سماع صوت غير طبيعي."
        ),
        (
            "⚙️ المحرك",
            "تابعي الأصوات والاهتزازات غير المعتادة ولا تتجاهليها."
        ),
        (
            "🛞 الإطارات",
            "راجعي ضغط الهواء وحالة الإطارات بصورة منتظمة."
        ),
        (
            "🛢️ زيت المحرك",
            "التزمي بجدول تغيير الزيت الموصى به من الشركة المصنعة."
        )
    ]

    for title, description in tips:
        with st.expander(title):
            st.write(description)

    st.info(
        "هذه النصائح للتوعية العامة ولا تغني عن الصيانة والفحص المتخصص."
    )


# ---------------- FOOTER ----------------

st.markdown(
    """
    <div class="footer">
        <div style="font-size:20px;color:#20c7b5;font-weight:800">
            🚗 AutoDoctor
        </div>
        Smart Car Diagnosis System
        <br>
        Designed by Mariam | © 2026
    </div>
    """,
    unsafe_allow_html=True
)