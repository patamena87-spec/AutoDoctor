import streamlit as st
import pandas as pd
import csv
import io
from datetime import datetime
from knowledge_base import get_all_rules, get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history

st.set_page_config(page_title="AutoDoctor | Smart Car Diagnosis", page_icon="🚗", layout="wide", initial_sidebar_state="expanded")
init_db()

APP_URL = "https://autodoctor-aok4rjjg3eefdnqvftnhag.streamlit.app/"
rules = get_all_rules()
symptoms = get_all_symptoms()

# ==================== NEON DESIGN ====================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root {
    --bg:#030812; --panel:#081728; --panel2:#0d2035;
    --border:#164866; --cyan:#00e5ff; --teal:#00ffc3;
    --white:#f4fbff; --muted:#9bb9ce;
}
html,body,[class*="css"]{font-family:'Cairo',sans-serif!important}
.stApp{
    background:
    radial-gradient(ellipse at 10% 0%,rgba(0,229,255,.12),transparent 34%),
    radial-gradient(ellipse at 90% 12%,rgba(0,255,195,.09),transparent 30%),
    linear-gradient(135deg,#030812 0%,#061323 50%,#020710 100%);
    color:var(--white)
}
[data-testid="stHeader"]{background:rgba(3,8,18,.78);backdrop-filter:blur(12px)}
[data-testid="stSidebar"]{
    background:linear-gradient(180deg,#071525,#030812);
    border-right:1px solid #123b57;
    box-shadow:5px 0 25px rgba(0,229,255,.04)
}
[data-testid="stSidebar"] *{color:#eaf8ff!important;font-family:'Cairo',sans-serif!important}
h1,h2,h3,h4{
    color:#f7fbff!important;font-weight:800!important;
    text-shadow:0 0 12px rgba(0,229,255,.08)
}
p,span,label,li,small{color:#dcecf7}
.stMarkdown,.stCaption{color:#dcecf7!important}

/* NEON METRICS */
div[data-testid="stMetric"]{
    background:linear-gradient(145deg,rgba(13,32,53,.96),rgba(5,16,29,.98));
    border:1px solid #14506c;border-radius:17px;padding:20px;
    box-shadow:0 0 14px rgba(0,229,255,.06),inset 0 0 18px rgba(0,229,255,.025);
    transition:.25s ease
}
div[data-testid="stMetric"]:hover{
    border-color:var(--cyan);
    box-shadow:0 0 22px rgba(0,229,255,.18);
    transform:translateY(-3px)
}
[data-testid="stMetricLabel"]{color:#a8c7dc!important}
[data-testid="stMetricValue"]{
    color:var(--cyan)!important;font-weight:800;
    text-shadow:0 0 15px rgba(0,229,255,.24)
}

/* INPUTS */
.stTextInput label,.stSelectbox label,.stMultiSelect label,
.stNumberInput label,.stRadio label{color:#eaf2fa!important;font-weight:700!important}
.stTextInput input,.stNumberInput input{
    background:#081a2c!important;color:#f2fbff!important;
    border-radius:11px!important;border:1px solid #1b5273!important
}
.stTextInput input:focus,.stNumberInput input:focus{
    border-color:var(--cyan)!important;
    box-shadow:0 0 0 1px var(--cyan),0 0 14px rgba(0,229,255,.13)!important
}
.stTextInput input::placeholder{color:#7895ac!important}
[data-baseweb="select"]>div{
    background:#081a2c!important;color:#effaff!important;
    border-radius:11px!important;border:1px solid #1b5273!important
}
[data-baseweb="select"] *{color:#effaff!important}
[data-testid="stMultiSelect"] span{color:#effaff!important}
[data-testid="stMultiSelect"] [data-baseweb="tag"]{
    background:#07516a!important;border:1px solid #00bcd4!important
}

/* GLOW BUTTONS */
.stButton button,.stFormSubmitButton button,
.stDownloadButton button,.stLinkButton a{
    background:linear-gradient(100deg,#00b9e8,#00ffc3)!important;
    color:#021421!important;border:1px solid rgba(0,255,195,.55)!important;
    border-radius:12px!important;font-family:'Cairo',sans-serif!important;
    font-weight:800!important;padding:10px 18px!important;
    transition:all .25s ease!important;
    box-shadow:0 0 10px rgba(0,229,255,.15)
}
.stButton button:hover,.stFormSubmitButton button:hover,
.stDownloadButton button:hover,.stLinkButton a:hover{
    background:linear-gradient(100deg,#48eaff,#66ffd8)!important;
    transform:translateY(-2px);
    box-shadow:0 0 22px rgba(0,229,255,.38),0 0 35px rgba(0,255,195,.12)
}

/* FORMS AND EXPANDERS */
div[data-testid="stForm"]{
    background:linear-gradient(145deg,#0a1b2e,#061323);
    border:1px solid #185273;border-radius:19px;padding:24px;
    box-shadow:0 0 18px rgba(0,229,255,.045)
}
div[data-testid="stExpander"]{
    background:#081a2c;border:1px solid #174563;
    border-radius:13px;transition:.2s ease
}
div[data-testid="stExpander"]:hover{
    border-color:#00a9ce;box-shadow:0 0 12px rgba(0,229,255,.08)
}
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p{color:#f4faff!important;font-weight:700}
.stTabs [data-baseweb="tab"]{color:#dcecf7!important;font-weight:700}
.stTabs [aria-selected="true"]{color:var(--cyan)!important}
[data-testid="stDataFrame"]{border:1px solid #174563;border-radius:12px;overflow:hidden}
hr{border-color:#1a3e59!important}
div[data-testid="stAlert"]{border-radius:12px}
footer,#MainMenu{visibility:hidden}
.block-container{padding-top:1.7rem;padding-bottom:3rem;max-width:1450px}

/* HERO */
.hero{
    position:relative;overflow:hidden;
    background:radial-gradient(ellipse at 85% 15%,rgba(0,255,195,.13),transparent 38%),
    linear-gradient(115deg,#07172a,#09283c 55%,#061525);
    border:1px solid #087a9b;border-radius:21px;padding:28px;
    margin-bottom:25px;
    box-shadow:0 0 22px rgba(0,229,255,.09),inset 0 0 22px rgba(0,229,255,.025)
}
.hero:after{
    content:"";position:absolute;width:230px;height:2px;
    right:-40px;top:18px;
    background:linear-gradient(90deg,transparent,#00e5ff,transparent);
    box-shadow:0 0 14px #00e5ff;
    animation:scan 4s ease-in-out infinite
}
@keyframes scan{
    0%{transform:translateX(90px);opacity:.2}
    50%{transform:translateX(-160px);opacity:1}
    100%{transform:translateX(90px);opacity:.2}
}
.hero h1{color:white!important;margin-bottom:8px}
.hero p{color:#b9d9e8!important;font-size:16px}

/* CONTENT CARDS */
.section-card{
    background:linear-gradient(145deg,#0b2035,#061424);
    border:1px solid #17506d;padding:20px;border-radius:16px;
    margin:10px 0;box-shadow:0 0 14px rgba(0,229,255,.045);
    transition:.25s ease
}
.section-card:hover{
    border-color:#00c9ef;box-shadow:0 0 19px rgba(0,229,255,.12)
}
.result-title{
    color:#00e5ff;font-size:25px;font-weight:800;
    text-shadow:0 0 12px rgba(0,229,255,.2)
}
.muted{color:#9bb9ce;font-size:13px}
.footer{text-align:center;color:#7895ac;padding:25px 0 5px}

/* SIDEBAR BRAND */
.sidebar-brand{
    text-align:center;padding:12px 0 20px;
    border-bottom:1px solid #164866;margin-bottom:17px
}
.sidebar-brand .logo{
    font-size:48px;filter:drop-shadow(0 0 12px rgba(0,229,255,.4))
}
.sidebar-brand .word{
    font-size:25px;font-weight:800;color:#00e5ff;
    text-shadow:0 0 12px rgba(0,229,255,.28)
}
.sidebar-brand .caption{color:#9bb9ce;font-size:12px;letter-spacing:2px}
</style>
""", unsafe_allow_html=True)

# ==================== HELPERS ====================
def get_history_data():
    rows = get_history()
    columns = ["رقم التشخيص","الشركة","الموديل","السنة","الأعراض","التشخيص","الخطورة","التاريخ"]
    return pd.DataFrame(rows, columns=columns)

def get_ranked_results(selected):
    results = []
    for rule in rules:
        matched = [s for s in rule["symptoms"] if s in selected]
        if not matched:
            continue
        percentage = len(matched) / len(rule["symptoms"]) * 100
        results.append({
            "diagnosis":rule["fault"],"cause":rule["cause"],
            "solution":rule["solution"],"severity":rule["severity"],
            "matched":matched,"percentage":round(percentage,1)
        })
    results.sort(key=lambda x:(x["percentage"],len(x["matched"])),reverse=True)
    return results[:3]

def severity_color(value):
    if value == "مرتفعة": return "#ff5b67"
    if value == "متوسطة": return "#ffb84d"
    if value == "منخفضة": return "#00ffc3"
    return "#a8b7ca"

def show_result_card(result, number=None):
    severity = result["severity"]
    color = severity_color(severity)
    title = f"{number}. {result['diagnosis']}" if number else result["diagnosis"]
    st.markdown(f"""
    <div class="section-card">
        <div style="color:#00e5ff;font-size:13px;font-weight:700">نتيجة التشخيص</div>
        <div class="result-title">{title}</div>
        <div style="margin-top:12px">
            <span style="color:#9bb9ce">درجة الخطورة:</span>
            <span style="color:{color};font-weight:800">{severity}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    col1,col2 = st.columns(2)
    with col1:
        st.markdown("**السبب المحتمل**")
        st.info(result.get("cause","غير محدد"))
    with col2:
        st.markdown("**الحل المقترح**")
        st.success(result["solution"])

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="logo">🚗</div>
        <div class="word">AutoDoctor</div>
        <div class="caption">SMART CAR DIAGNOSIS</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    page_options = ["الرئيسية","تشخيص الأعطال","الإحصائيات","سجل التشخيصات","قاعدة المعرفة","نصائح الصيانة"]
    default_page = st.session_state.get("page","الرئيسية")
    if default_page not in page_options:
        default_page = "الرئيسية"

    page = st.radio("القائمة الرئيسية",page_options,index=page_options.index(default_page))
    st.session_state["page"] = page
    st.divider()
    st.link_button("🌐 فتح التطبيق المنشور",APP_URL)
    st.markdown('<div class="footer">AutoDoctor ©️ 2026</div>',unsafe_allow_html=True)

# ==================== HOME ====================
if page == "الرئيسية":
    history = get_history()
    total = len(history)
    high = sum(1 for row in history if row[6] == "مرتفعة")
    medium = sum(1 for row in history if row[6] == "متوسطة")
    low = sum(1 for row in history if row[6] == "منخفضة")

    st.markdown("""
    <div class="hero">
        <h1>🚗 AutoDoctor</h1>
        <p>تشخيص ذكي للأعطال • تحليل الأعراض • حلول مقترحة</p>
    </div>
    """,unsafe_allow_html=True)

    st.subheader("نظرة عامة على النظام")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("قواعد المعرفة",len(rules),"قواعد الأعطال")
    c2.metric("الأعراض المتاحة",len(symptoms),"عرض مختلف")
    c3.metric("إجمالي التشخيصات",total,"تشخيص محفوظ")
    c4.metric("خطورة مرتفعة",high,"حالات مسجلة")
    st.divider()

    st.subheader("ابدئي من هنا")
    col1,col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="section-card">
            <div style="font-size:35px;filter:drop-shadow(0 0 8px #00e5ff)">🔍</div>
            <h3>تشخيص الأعطال</h3>
            <p>اختاري أعراض السيارة للحصول على الأعطال المحتملة والحلول.</p>
        </div>
        """,unsafe_allow_html=True)
        if st.button("ابدئي التشخيص",use_container_width=True):
            st.session_state["page"] = "تشخيص الأعطال"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="section-card">
            <div style="font-size:35px;filter:drop-shadow(0 0 8px #00e5ff)">📊</div>
            <h3>تحليل البيانات</h3>
            <p>تابعي التشخيصات السابقة والإحصائيات ودرجات الخطورة.</p>
        </div>
        """,unsafe_allow_html=True)
        if st.button("عرض الإحصائيات",use_container_width=True):
            st.session_state["page"] = "الإحصائيات"
            st.rerun()

    st.subheader("آخر التشخيصات")
    if history:
        st.dataframe(get_history_data().head(5),use_container_width=True,hide_index=True)
    else:
        st.info("لا توجد تشخيصات سابقة حتى الآن.")

# ==================== DIAGNOSIS ====================
elif page == "تشخيص الأعطال":
    st.markdown("""
    <div class="hero">
        <h1>🔍 تشخيص أعطال السيارات</h1>
        <p>أدخلي بيانات السيارة واختاري الأعراض الظاهرة للحصول على تشخيص مبدئي.</p>
    </div>
    """,unsafe_allow_html=True)

    with st.form("diagnosis_form"):
        st.subheader("بيانات السيارة")
        c1,c2,c3 = st.columns(3)
        with c1:
            car_make = st.text_input("الشركة المصنعة",placeholder="Toyota")
        with c2:
            car_model = st.text_input("موديل السيارة",placeholder="Corolla")
        with c3:
            car_year = st.text_input("سنة الصنع",placeholder="2018")

        st.divider()
        st.subheader("الأعراض")
        selected_symptoms = st.multiselect(
            "اختاري كل الأعراض التي تلاحظينها",
            options=symptoms,help="يمكن اختيار أكثر من عرض."
        )
        submitted = st.form_submit_button("🔍 تشخيص العطل الآن",use_container_width=True)

    if submitted:
        if not selected_symptoms:
            st.warning("من فضلك اختاري عرضًا واحدًا على الأقل.")
        else:
            result,score = diagnose(selected_symptoms)
            save_diagnosis(car_make,car_model,car_year,selected_symptoms,result)
            ranked_results = get_ranked_results(selected_symptoms)

            st.session_state["last_diagnosis"] = {
                "car_make":car_make,"car_model":car_model,"car_year":car_year,
                "selected_symptoms":selected_symptoms,"result":result,
                "score":score,"ranked_results":ranked_results,
                "date":datetime.now().strftime("%Y-%m-%d %H:%M:%S")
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
            st.error("تنبيه: قد تكون المشكلة خطيرة. أوقفي استخدام السيارة إذا كان ذلك آمنًا واطلبي فحصًا متخصصًا.")
        else:
            st.info("هذا التشخيص مبدئي ويحتاج إلى تأكيد بالفحص الفني.")

        st.divider()
        st.subheader("🔎 احتمالات الأعطال الأخرى")
        if data["ranked_results"]:
            for index,item in enumerate(data["ranked_results"],start=1):
                with st.expander(f"{index}. {item['diagnosis']} — {item['percentage']}% تطابق"):
                    show_result_card(item)
                    st.progress(item["percentage"]/100)
                    st.caption("الأعراض المتطابقة: " + "، ".join(item["matched"]))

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
{result.get('cause','غير محدد')}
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
            data="\ufeff"+report,
            file_name="AutoDoctor_Report.txt",
            mime="text/plain",
            use_container_width=True
        )

# ==================== STATISTICS ====================
elif page == "الإحصائيات":
    st.markdown("""
    <div class="hero">
        <h1>📊 لوحة الإحصائيات</h1>
        <p>تحليل بيانات التشخيصات المسجلة في النظام.</p>
    </div>
    """,unsafe_allow_html=True)

    history = get_history()
    high = sum(1 for row in history if row[6] == "مرتفعة")
    medium = sum(1 for row in history if row[6] == "متوسطة")
    low = sum(1 for row in history if row[6] == "منخفضة")

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("كل التشخيصات",len(history))
    c2.metric("مرتفعة الخطورة",high)
    c3.metric("متوسطة الخطورة",medium)
    c4.metric("منخفضة الخطورة",low)

    if history:
        st.divider()
        st.subheader("توزيع درجات الخطورة")
        chart_df = pd.DataFrame({
            "درجة الخطورة":["مرتفعة","متوسطة","منخفضة"],
            "عدد الحالات":[high,medium,low]
        })
        st.bar_chart(chart_df,x="درجة الخطورة",y="عدد الحالات")
        st.subheader("التشخيصات الأخيرة")
        st.dataframe(get_history_data(),use_container_width=True,hide_index=True)
    else:
        st.info("لا توجد بيانات كافية لعرض الإحصائيات.")

# ==================== HISTORY ====================
elif page == "سجل التشخيصات":
    st.markdown("""
    <div class="hero">
        <h1>🗂️ سجل التشخيصات</h1>
        <p>عرض وبحث وتحميل جميع التشخيصات المحفوظة.</p>
    </div>
    """,unsafe_allow_html=True)

    df = get_history_data()
    if not df.empty:
        search = st.text_input("🔎 البحث في السجل",placeholder="اكتبي اسم السيارة أو العطل...")
        if search:
            mask = df.astype(str).apply(
                lambda col:col.str.contains(search,case=False,na=False)
            ).any(axis=1)
            filtered_df = df[mask]
        else:
            filtered_df = df

        st.metric("عدد النتائج",len(filtered_df))
        st.dataframe(filtered_df,use_container_width=True,hide_index=True)

        csv_buffer = io.StringIO()
        writer = csv.writer(csv_buffer)
        writer.writerow(df.columns.tolist())
        writer.writerows(filtered_df.values.tolist())

        st.download_button(
            "📥 تحميل السجل بصيغة CSV",
            data="\ufeff"+csv_buffer.getvalue(),
            file_name="AutoDoctor_History.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.info("لا توجد تشخيصات محفوظة حتى الآن.")

# ==================== KNOWLEDGE BASE ====================
elif page == "قاعدة المعرفة":
    st.markdown("""
    <div class="hero">
        <h1>🧠 قاعدة المعرفة</h1>
        <p>مجموعة القواعد التي يعتمد عليها النظام في تشخيص الأعطال.</p>
    </div>
    """,unsafe_allow_html=True)

    selected_severity = st.selectbox("تصفية حسب درجة الخطورة",["الكل","مرتفعة","متوسطة","منخفضة"])
    search_fault = st.text_input("البحث عن عطل",placeholder="اكتبي اسم العطل...")
    visible_rules = rules

    if selected_severity != "الكل":
        visible_rules = [r for r in visible_rules if r["severity"] == selected_severity]
    if search_fault:
        visible_rules = [r for r in visible_rules if search_fault.lower() in r["fault"].lower()]

    st.write(f"عدد القواعد: {len(visible_rules)}")
    for index,rule in enumerate(visible_rules,start=1):
        with st.expander(f"{index}. {rule['fault']} | {rule['severity']}"):
            st.markdown("**الأعراض المرتبطة**")
            for symptom in rule["symptoms"]:
                st.write("• "+symptom)
            st.markdown("**السبب المحتمل**")
            st.info(rule["cause"])
            st.markdown("**الحل المقترح**")
            st.success(rule["solution"])

# ==================== MAINTENANCE ====================
elif page == "نصائح الصيانة":
    st.markdown("""
    <div class="hero">
        <h1>🛠️ نصائح الصيانة</h1>
        <p>إرشادات عامة تساعدك على الاهتمام بسيارتك.</p>
    </div>
    """,unsafe_allow_html=True)

    tips = [
        ("🔋 البطارية","افحصي أقطاب البطارية والتوصيلات وتابعي حالة الشحن."),
        ("🌡️ نظام التبريد","راقبي مستوى سائل التبريد، ولا تفتحي غطاء الردياتير والمحرك ساخن."),
        ("🛑 الفرامل","افحصي الفرامل فورًا عند ملاحظة ضعف في الأداء أو سماع صوت غير طبيعي."),
        ("⚙️ المحرك","تابعي الأصوات والاهتزازات غير المعتادة ولا تتجاهليها."),
        ("🛞 الإطارات","راجعي ضغط الهواء وحالة الإطارات بصورة منتظمة."),
        ("🛢️ زيت المحرك","التزمي بجدول تغيير الزيت الموصى به من الشركة المصنعة.")
    ]

    for title,description in tips:
        with st.expander(title):
            st.write(description)

    st.info("هذه النصائح للتوعية العامة ولا تغني عن الصيانة والفحص المتخصص.")

# ==================== FOOTER ====================
st.markdown("""
<div class="footer">
    <div style="font-size:20px;color:#00e5ff;font-weight:800;text-shadow:0 0 10px rgba(0,229,255,.25)">
        🚗 AutoDoctor
    </div>
    Smart Car Diagnosis System
    <br>©️ 2026
</div>
""",unsafe_allow_html=True)
