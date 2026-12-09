import streamlit as st
import sqlite3
from datetime import datetime

DB_NAME = "autodoctor.db"

# قاعدة المعرفة: أعراض السيارة، السبب المحتمل، والحل المقترح
RULES = [
    {
        "symptoms": ["المحرك لا يعمل", "صوت تكتكة عند التشغيل"],
        "diagnosis": "ضعف أو نفاد البطارية",
        "solution": "افحص البطارية والأقطاب، ثم اشحنها أو استبدلها عند الحاجة.",
        "severity": "متوسطة",
    },
    {
        "symptoms": ["المحرك لا يعمل", "الإضاءة ضعيفة"],
        "diagnosis": "البطارية ضعيفة",
        "solution": "اختبر جهد البطارية وتأكد من سلامة التوصيلات.",
        "severity": "متوسطة",
    },
    {
        "symptoms": ["ارتفاع درجة حرارة المحرك", "نقص سائل التبريد"],
        "diagnosis": "مشكلة في نظام التبريد أو وجود تسريب",
        "solution": "افحص مستوى سائل التبريد والخراطيم والرادياتير. لا تفتح غطاء الردياتير والمحرك ساخن.",
        "severity": "مرتفعة",
    },
    {
        "symptoms": ["دخان أسود من العادم", "زيادة استهلاك الوقود"],
        "diagnosis": "احتراق غير كامل أو خلل في خليط الوقود والهواء",
        "solution": "افحص فلتر الهواء والحساسات ونظام حقن الوقود لدى فني مختص.",
        "severity": "متوسطة",
    },
    {
        "symptoms": ["اهتزاز المحرك", "تقطيع أثناء القيادة"],
        "diagnosis": "احتمال خلل في شمعات الإشعال أو نظام الوقود",
        "solution": "افحص شمعات الإشعال وملفاتها ونظام الوقود.",
        "severity": "متوسطة",
    },
    {
        "symptoms": ["صوت صفير عند الفرملة", "ضعف الفرامل"],
        "diagnosis": "تآكل تيل الفرامل أو مشكلة في نظام الفرامل",
        "solution": "أوقف استخدام السيارة إذا كان أداء الفرامل ضعيفًا، وافحصها فورًا لدى مختص.",
        "severity": "مرتفعة",
    },
    {
        "symptoms": ["صعوبة تغيير السرعات", "صوت غير طبيعي من ناقل الحركة"],
        "diagnosis": "احتمال مشكلة في ناقل الحركة أو زيت الفتيس",
        "solution": "افحص مستوى وحالة زيت ناقل الحركة واستشر فنيًا متخصصًا.",
        "severity": "مرتفعة",
    },
    {
        "symptoms": ["ضعف التكييف", "هواء غير بارد"],
        "diagnosis": "احتمال نقص غاز التبريد أو خلل في نظام التكييف",
        "solution": "افحص النظام لدى فني تكييف سيارات.",
        "severity": "منخفضة",
    },
]

ALL_SYMPTOMS = sorted({symptom for rule in RULES for symptom in rule["symptoms"]})

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS diagnoses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                car_make TEXT,
                car_model TEXT,
                car_year TEXT,
                symptoms TEXT,
                diagnosis TEXT,
                solution TEXT,
                severity TEXT,
                created_at TEXT
            )
        """)

def diagnose(selected_symptoms):
    best_rule = None
    best_score = 0
    for rule in RULES:
        score = len(set(selected_symptoms) & set(rule["symptoms"]))
        if score > best_score:
            best_score = score
            best_rule = rule
    if best_rule:
        return best_rule, best_score
    return {
        "diagnosis": "لم يتم العثور على تشخيص مطابق في قاعدة المعرفة",
        "solution": "جرّب اختيار أعراض أخرى أو استشر فني صيانة متخصص.",
        "severity": "غير محددة",
        "symptoms": [],
    }, 0

def save_diagnosis(car_make, car_model, car_year, symptoms, result):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            INSERT INTO diagnoses
            (car_make, car_model, car_year, symptoms, diagnosis, solution, severity, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            car_make, car_model, car_year, "، ".join(symptoms),
            result["diagnosis"], result["solution"], result["severity"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

def get_history():
    with sqlite3.connect(DB_NAME) as conn:
        return conn.execute("""
            SELECT id, car_make, car_model, car_year, symptoms, diagnosis, severity, created_at
            FROM diagnoses ORDER BY id DESC LIMIT 100
        """).fetchall()

# واجهة التطبيق
st.set_page_config(page_title="AutoDoctor", page_icon="🚗", layout="wide")

init_db()

st.title("🚗 AutoDoctor")
st.subheader("النظام الخبير لتشخيص أعطال السيارات")
st.write("اختار أعراض السيارة للحصول على تشخيص مبدئي من قاعدة المعرفة.")

with st.form("diagnosis_form"):
    col1, col2, col3 = st.columns(3)
    with col1:
        car_make = st.text_input("الشركة المصنعة", placeholder="مثال: Toyota")
    with col2:
        car_model = st.text_input("موديل السيارة", placeholder="مثال: Corolla")
    with col3:
        car_year = st.text_input("سنة الصنع", placeholder="مثال: 2018")

    selected_symptoms = st.multiselect(
        "اختار الأعراض الظاهرة على السيارة",
        options=ALL_SYMPTOMS,
        help="يمكن اختيار أكثر من عرض."
    )
    submitted = st.form_submit_button("🔍 تشخيص العطل", use_container_width=True)

if submitted:
    if not selected_symptoms:
        st.warning("من فضلك اختار عرضًا واحدًا على الأقل.")
    else:
        result, score = diagnose(selected_symptoms)
        save_diagnosis(car_make, car_model, car_year, selected_symptoms, result)

        st.divider()
        st.subheader("📋 نتيجة التشخيص")
        st.metric("العطل المحتمل", result["diagnosis"])
        st.write("**الحل المقترح:**", result["solution"])
        st.write("**درجة الخطورة:**", result["severity"])
        st.caption(f"تطابق الأعراض مع قاعدة المعرفة: {score} عرض/أعراض.")

        if result["severity"] == "مرتفعة":
            st.error("تنبيه: قد تكون المشكلة خطيرة. يُفضّل إيقاف السيارة وفحصها لدى فني متخصص.")
        else:
            st.info("هذا تشخيص مبدئي تعليمي، وليس بديلًا عن فحص فني متخصص.")

st.divider()
with st.expander("🗂️ سجل التشخيصات السابقة"):
    history = get_history()
    if history:
        st.dataframe(
            history,
            use_container_width=True,
            column_config={
                "id": "رقم",
                "car_make": "الشركة",
                "car_model": "الموديل",
                "car_year": "السنة",
                "symptoms": "الأعراض",
                "diagnosis": "التشخيص",
                "severity": "الخطورة",
                "created_at": "التاريخ",
            }
        )
    else:
        st.write("لا توجد تشخيصات محفوظة حتى الآن.")    