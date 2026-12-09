import streamlit as st
import pandas as pd
from datetime import date

from knowledge_base import get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history

st.set_page_config(
    page_title="AutoDoctor Pro",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# ---------- Theme / RTL ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');
html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Cairo', sans-serif;
}
.stApp {
    background: radial-gradient(circle at 80% 0%, #07345a 0%, #06182f 38%, #020b18 100%);
    color: #eaf6ff;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061b34, #03101f);
    border-right: 1px solid #0b4264;
}
.block-container { padding-top: 1.2rem; }
h1, h2, h3, p, label, .stMarkdown { direction: rtl; text-align: right; }
.hero {
    padding: 24px 28px; border: 1px solid #087f9b; border-radius: 18px;
    background: linear-gradient(105deg, rgba(4,30,57,.96), rgba(0,126,157,.24));
    box-shadow: 0 0 25px rgba(0,210,230,.08); margin-bottom: 18px;
}
.hero h1 { margin: 0; font-size: 2.5rem; color: #f3fbff; }
.hero h1 span { color: #00d5e8; }
.hero p { color: #c9e7f5; margin-bottom: 0; }
.metric {
    border: 1px solid #14517a; border-radius: 14px; padding: 16px;
    background: linear-gradient(145deg, #0c2848, #07172c);
    min-height: 110px;
}
.metric .label { color: #b8d5e8; font-size: .92rem; }
.metric .value { color: #f7fcff; font-size: 2rem; font-weight: 800; }
.panel {
    background: rgba(6,26,49,.85); border: 1px solid #164b70;
    border-radius: 16px; padding: 18px; margin: 10px 0;
}
.stButton > button, .stDownloadButton > button {
    background: linear-gradient(90deg, #00b9d1, #00d7b2);
    color: #021421; border: 0; border-radius: 10px; font-weight: 800;
    width: 100%; min-height: 44px;
}
div[data-testid="stForm"] { background: rgba(8,34,60,.75); padding: 16px; border: 1px solid #164b70; border-radius: 14px; }
small, .muted { color: #b7d2e4; }
</style>
""", unsafe_allow_html=True)

# ---------- Data helpers ----------
def load_history():
    rows = get_history()
    cols = ["ID", "ماركة السيارة", "موديل السيارة", "سنة الصنع", "الأعراض", "التشخيص", "درجة الخطورة", "التاريخ"]
    return pd.DataFrame(rows, columns=cols) if rows else pd.DataFrame(columns=cols)

history_df = load_history()
symptoms_list = get_all_symptoms() or []

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:12px 0 18px">
      <div style="font-size:3rem">🚘</div>
      <div style="font-size:1.8rem;font-weight:800;color:#f4fbff">Auto<span style="color:#00d5e8">Doctor</span></div>
      <div style="color:#b8d5e8">PRO • Expert Car Diagnosis</div>
    </div>
    """, unsafe_allow_html=True)
    page = st.radio(
        "القائمة الرئيسية",
        ["الرئيسية والتشخيص", "سجل التشخيصات", "الصيانة الوقائية", "عن المشروع"],
        index=0,
    )
    st.markdown("---")
    st.caption("MARIAM'S PROJECT")
    st.markdown("**AutoDoctor Pro © 2026**")

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <h1>🚗 Auto<span>Doctor Pro</span></h1>
  <p>النظام الخبير الذكي للتشخيص المبدئي لأعطال السيارات — تحليل الأعراض وتقديم الأسباب والحلول المقترحة.</p>
</div>
""", unsafe_allow_html=True)

# ---------- Home ----------
if page == "الرئيسية والتشخيص":
    total_diagnoses = len(history_df)
    total_symptoms = len(symptoms_list)
    high_count = 0
    if not history_df.empty and "درجة الخطورة" in history_df.columns:
        high_count = int(history_df["درجة الخطورة"].astype(str).str.contains("عالية|High", case=False, na=False).sum())

    m1, m2, m3 = st.columns(3)
    for col, label, value, emoji in [
        (m1, "إجمالي التشخيصات", total_diagnoses, "📋"),
        (m2, "عدد الأعراض المتاحة", total_symptoms, "🚘"),
        (m3, "حالات الخطورة العالية", high_count, "⚠️"),
    ]:
        with col:
            st.markdown(f'<div class="metric"><div class="label">{emoji} {label}</div><div class="value">{value}</div></div>', unsafe_allow_html=True)

    st.markdown("### 🔧 تشخيص عطل السيارة")
    with st.form("diagnosis_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            car_make = st.selectbox("ماركة السيارة", ["Toyota", "Hyundai", "BMW", "Mercedes", "Kia", "Nissan", "Chevrolet", "Other"])
        with c2:
            car_model = st.text_input("موديل السيارة", placeholder="مثال: Corolla")
        with c3:
            car_year = st.number_input("سنة الصنع", min_value=1980, max_value=date.today().year, value=2020, step=1)

        selected_symptoms = st.multiselect("اختاري الأعراض التي تظهر على السيارة", symptoms_list, placeholder="حددي عرضًا واحدًا أو أكثر...")
        submitted = st.form_submit_button("🔍 تشخيص العطل الآن")

    if submitted:
        if not selected_symptoms:
            st.warning("من فضلك اختاري عرضًا واحدًا على الأقل.")
        else:
            result, score = diagnose(selected_symptoms)
            if result:
                save_diagnosis(car_make, car_model, int(car_year), selected_symptoms, result)
                st.session_state["last_result"] = {
                    "car_make": car_make, "car_model": car_model, "car_year": int(car_year),
                    "symptoms": selected_symptoms, "result": result, "score": score,
                }
                st.success("تم حفظ التشخيص في سجل التشخيصات.")
            else:
                st.info("لم يتم العثور على تشخيص مطابق بشكل كافٍ. جرّبي اختيار أعراض إضافية.")

    last = st.session_state.get("last_result")
    if last:
        result = last["result"]
        score = last.get("score", 0)
        diagnosis = result.get("diagnosis", "تشخيص غير محدد")
        cause = result.get("cause", "لم يتم تحديد السبب")
        solution = result.get("solution", "يرجى مراجعة فني متخصص")
        severity = result.get("severity", "متوسطة")
        st.markdown("### 📊 نتيجة التشخيص")
        r1, r2, r3 = st.columns(3)
        with r1:
            st.markdown(f'<div class="metric"><div class="label">🩺 التشخيص المحتمل</div><div class="value" style="font-size:1.25rem">{diagnosis}</div></div>', unsafe_allow_html=True)
        with r2:
            st.markdown(f'<div class="metric"><div class="label">🛠️ السبب المحتمل</div><div style="font-size:1.05rem;font-weight:700">{cause}</div></div>', unsafe_allow_html=True)
        with r3:
            st.markdown(f'<div class="metric"><div class="label">🚨 درجة الخطورة</div><div class="value" style="font-size:1.35rem">{severity}</div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="panel"><h3>💡 الحل المقترح</h3><p>{solution}</p><hr><p><b>نسبة تطابق الأعراض:</b> {score}%</p><p class="muted">هذا تشخيص مبدئي للمساعدة فقط، ويجب تأكيده لدى فني سيارات متخصص.</p></div>', unsafe_allow_html=True)
        st.markdown("**الأعراض التي تم اختيارها:**")
        st.write("، ".join(last["symptoms"]))

# ---------- History ----------
elif page == "سجل التشخيصات":
    st.markdown("### 📚 سجل التشخيصات السابقة")
    if history_df.empty:
        st.info("لا توجد تشخيصات محفوظة حتى الآن.")
    else:
        search = st.text_input("🔎 البحث باسم السيارة أو التشخيص")
        filtered = history_df.copy()
        if search:
            mask = filtered.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
            filtered = filtered[mask]
        st.dataframe(filtered, use_container_width=True, hide_index=True)
        st.download_button("⬇️ تنزيل السجل بصيغة CSV", filtered.to_csv(index=False).encode("utf-8-sig"), "AutoDoctor_History.csv", "text/csv")
        st.markdown("### 📈 أكثر التشخيصات تكرارًا")
        if "التشخيص" in filtered.columns and not filtered.empty:
            counts = filtered["التشخيص"].value_counts()
            st.bar_chart(counts)

# ---------- Preventive maintenance ----------
elif page == "الصيانة الوقائية":
    st.markdown("### 🧰 الصيانة الوقائية")
    st.write("إرشادات عامة للمساعدة في الحفاظ على السيارة. راجعي دليل السيارة لتحديد المواعيد المناسبة حسب الموديل والاستخدام.")
    tips = [
        ("🛢️ زيت المحرك", "افحصي مستوى الزيت بانتظام، وغيّريه وفق جدول الشركة المصنّعة."),
        ("🌬️ فلتر الهواء", "افحصي الفلتر دوريًا واستبدليه إذا كان متسخًا أو حسب توصيات الشركة."),
        ("🛑 الفرامل", "راقبي أي صوت غير معتاد أو تغير في أداء الفرامل، واطلبي فحصًا متخصصًا فورًا."),
        ("🔋 البطارية", "افحصي أقطاب البطارية وتابعي علامات ضعف التشغيل."),
        ("🌡️ نظام التبريد", "تابعي مؤشر الحرارة ومستوى سائل التبريد، ولا تفتحي غطاء الردياتير وهو ساخن."),
        ("🛞 الإطارات", "افحصي ضغط الهواء وحالة الإطارات بانتظام."),
    ]
    for title, desc in tips:
        st.markdown(f'<div class="panel"><h3>{title}</h3><p>{desc}</p></div>', unsafe_allow_html=True)

# ---------- About ----------
else:
    st.markdown("### ℹ️ عن AutoDoctor Pro")
    st.markdown("""
    <div class="panel">
    <p><b>AutoDoctor Pro</b> هو نموذج نظام خبير تعليمي لتشخيص أعطال السيارات مبدئيًا اعتمادًا على الأعراض المدخلة وقاعدة المعرفة.</p>
    <h3>أهداف المشروع</h3>
    <ul>
      <li>مساعدة المستخدم على فهم الأسباب المحتملة للعطل.</li>
      <li>عرض حلول أولية وإرشادات آمنة.</li>
      <li>حفظ التشخيصات السابقة وتحليلها.</li>
      <li>توضيح تطبيق قواعد النظام الخبير في مجال السيارات.</li>
    </ul>
    <h3>التقنيات المستخدمة</h3>
    <p>Python • Streamlit • SQLite • Expert System / Rule-Based Inference</p>
    <p class="muted">النظام لا يغني عن الفحص الفعلي لدى فني متخصص.</p>
    </div>
    """, unsafe_allow_html=True)
