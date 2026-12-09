
import streamlit as st
import csv
import io
from datetime import datetime

from knowledge_base import get_all_rules, get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history


# إعدادات التطبيق
st.set_page_config(
    page_title="AutoDoctor",
    page_icon="🚗",
    layout="wide"
)

init_db()

APP_URL = "https://autodoctor-aok4rjjg3eefdnqvftnhag.streamlit.app/"
rules = get_all_rules()
symptoms = get_all_symptoms()
history = get_history()

total_diagnoses = len(history)
high_severity = sum(1 for row in history if row[6] == "مرتفعة")


# تصميم الواجهة
st.markdown("""
<style>
.stApp {
    background: #0b1220;
    color: #f1f5f9;
}
section[data-testid="stSidebar"] {
    background: #111c30;
}
h1, h2, h3 {
    color: #e2e8f0;
}
div[data-testid="stMetric"] {
    background: #14243a;
    border: 1px solid #263b55;
    padding: 18px;
    border-radius: 12px;
}
.stButton button, .stDownloadButton button {
    border-radius: 9px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# القائمة الجانبية
st.sidebar.title("🚗 AutoDoctor")
st.sidebar.caption("نظام خبير لتشخيص أعطال السيارات")

page = st.sidebar.radio(
    "التنقل بين الصفحات",
    [
        "الرئيسية",
        "تشخيص الأعطال",
        "الإحصائيات",
        "سجل التشخيصات",
        "قاعدة المعرفة",
        "نصائح الصيانة"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Mariam's Project")
st.sidebar.link_button("فتح التطبيق المنشور", APP_URL)


# تجهيز نتائج التشخيص
def get_ranked_results(selected_symptoms):
    results = []

    for rule in rules:
        matched = [
            symptom for symptom in rule["symptoms"]
            if symptom in selected_symptoms
        ]

        if not matched:
            continue

        percentage = (
            len(matched) / len(rule["symptoms"])
        ) * 100

        results.append({
            "diagnosis": rule["fault"],
            "cause": rule["cause"],
            "solution": rule["solution"],
            "severity": rule["severity"],
            "symptoms": rule["symptoms"],
            "matched": matched,
            "percentage": round(percentage, 1)
        })

    results.sort(
        key=lambda item: item["percentage"],
        reverse=True
    )

    return results[:3]


# تحويل السجل إلى بيانات مفهومة
def history_as_dicts(rows):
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

    return [
        dict(zip(columns, row))
        for row in rows
    ]


# الصفحة الرئيسية
if page == "الرئيسية":

    st.title("🚗 AutoDoctor")
    st.subheader("النظام الذكي لتشخيص أعطال السيارات")
    st.write(
        "يساعدك النظام على تحديد الأعطال المحتملة "
        "باستخدام الأعراض وقواعد المعرفة."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("قواعد المعرفة", len(rules))
    col2.metric("الأعراض", len(symptoms))
    col3.metric("التشخيصات", total_diagnoses)
    col4.metric("الأعطال مرتفعة الخطورة", high_severity)

    st.divider()

    st.subheader("ماذا تريد أن تفعل؟")
    st.write("اختاري صفحة من القائمة الجانبية للبدء.")

    st.info(
        "ابدئي بصفحة تشخيص الأعطال، ثم اختاري الأعراض "
        "التي تظهر على السيارة."
    )

    if st.button("تحديث البيانات"):
        st.rerun()


# صفحة التشخيص
elif page == "تشخيص الأعطال":

    st.title("🔍 تشخيص أعطال السيارات")
    st.write("أدخلي بيانات السيارة واختاري الأعراض.")

    with st.form("diagnosis_form"):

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
                placeholder="2018"
            )

        selected_symptoms = st.multiselect(
            "اختاري الأعراض الظاهرة",
            options=symptoms,
            help="يمكن اختيار أكثر من عرض."
        )

        submitted = st.form_submit_button(
            "تشخيص العطل",
            use_container_width=True
        )

    if submitted:

        if not selected_symptoms:
            st.warning("اختاري عرضًا واحدًا على الأقل.")

        else:
            result, score = diagnose(selected_symptoms)

            save_diagnosis(
                car_make,
                car_model,
                car_year,
                selected_symptoms,
                result
            )

            ranked_results = get_ranked_results(
                selected_symptoms
            )

            st.session_state["last_diagnosis"] = {
                "car_make": car_make,
                "car_model": car_model,
                "car_year": car_year,
                "selected_symptoms": selected_symptoms,
                "result": result,
                "score": score,
                "ranked_results": ranked_results,
                "date": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            st.success("تم التشخيص وحفظ النتيجة بنجاح!")


    if "last_diagnosis" in st.session_state:

        data = st.session_state["last_diagnosis"]

        st.divider()
        st.subheader("📋 نتيجة التشخيص")

        st.metric(
            "العطل الأقرب",
            data["result"]["diagnosis"]
        )

        st.write("**السبب المحتمل:**")
        st.write(data["result"].get("cause", "غير محدد"))

        st.write("**الحل المقترح:**")
        st.write(data["result"]["solution"])

        st.write("**درجة الخطورة:**")
        severity = data["result"]["severity"]

        if severity == "مرتفعة":
            st.error(severity)
            st.warning(
                "قد تكون المشكلة خطيرة. أوقفي استخدام السيارة "
                "إذا كان ذلك آمنًا، واطلبي فحصًا متخصصًا."
            )
        elif severity == "متوسطة":
            st.warning(severity)
        else:
            st.success(severity)

        st.write("**الأعراض المختارة:**")
        st.write("، ".join(data["selected_symptoms"]))

        st.divider()
        st.subheader("احتمالات الأعطال الأخرى")

        if data["ranked_results"]:
            for index, item in enumerate(
                data["ranked_results"], start=1
            ):
                with st.expander(
                    f"{index}. {item['diagnosis']} — "
                    f"{item['percentage']}%"
                ):
                    st.write("**السبب:**", item["cause"])
                    st.write("**الحل:**", item["solution"])
                    st.write("**الخطورة:**", item["severity"])
                    st.write(
                        "**الأعراض المتطابقة:**",
                        "، ".join(item["matched"])
                    )

        report = f"""
AutoDoctor - تقرير تشخيص السيارة

الشركة: {data['car_make']}
الموديل: {data['car_model']}
السنة: {data['car_year']}

الأعراض:
{chr(10).join(data['selected_symptoms'])}

التشخيص:
{data['result']['diagnosis']}

السبب:
{data['result'].get('cause', 'غير محدد')}

الحل:
{data['result']['solution']}

درجة الخطورة:
{data['result']['severity']}

تاريخ التقرير:
{data['date']}

هذا تشخيص مبدئي تعليمي وليس بديلاً عن الفحص الفني.
"""

        st.download_button(
            "تحميل تقرير التشخيص",
            data=report,
            file_name="AutoDoctor_Report.txt",
            mime="text/plain",
            use_container_width=True
        )


# صفحة الإحصائيات
elif page == "الإحصائيات":

    st.title("📊 إحصائيات المشروع")

    history = get_history()

    total = len(history)
    high = sum(1 for row in history if row[6] == "مرتفعة")
    medium = sum(1 for row in history if row[6] == "متوسطة")
    low = sum(1 for row in history if row[6] == "منخفضة")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("كل التشخيصات", total)
    col2.metric("مرتفعة", high)
    col3.metric("متوسطة", medium)
    col4.metric("منخفضة", low)

    st.divider()

    if total > 0:
        st.subheader("توزيع درجات الخطورة")

        chart_data = {
            "درجة الخطورة": ["مرتفعة", "متوسطة", "منخفضة"],
            "عدد التشخيصات": [high, medium, low]
        }

        st.bar_chart(
            chart_data,
            x="درجة الخطورة",
            y="عدد التشخيصات"
        )

        st.subheader("أحدث التشخيصات")

        display_rows = history_as_dicts(history[:10])
        st.dataframe(
            display_rows,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("لا توجد بيانات كافية لعرض الإحصائيات.")


# صفحة سجل التشخيصات
elif page == "سجل التشخيصات":

    st.title("🗂️ سجل التشخيصات السابقة")

    history = get_history()

    if history:

        search = st.text_input(
            "ابحثي باسم السيارة أو التشخيص"
        )

        filtered = []

        for row in history:
            searchable = " ".join(
                str(value) for value in row
            ).lower()

            if search.lower() in searchable:
                filtered.append(row)

        st.write(f"عدد النتائج: {len(filtered)}")

        st.dataframe(
            history_as_dicts(filtered),
            use_container_width=True,
            hide_index=True
        )

        csv_buffer = io.StringIO()
        writer = csv.writer(csv_buffer)

        writer.writerow([
            "ID", "Car Make", "Car Model", "Year",
            "Symptoms", "Diagnosis", "Severity", "Date"
        ])

        writer.writerows(filtered)

        st.download_button(
            "تحميل السجل CSV",
            data="\ufeff" + csv_buffer.getvalue(),
            file_name="AutoDoctor_History.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info("لا توجد تشخيصات محفوظة حتى الآن.")


# صفحة قاعدة المعرفة
elif page == "قاعدة المعرفة":

    st.title("🧠 قاعدة المعرفة")
    st.write("قواعد الأعطال والأسباب والحلول الموجودة في النظام.")

    severity_filter = st.selectbox(
        "تصفية حسب درجة الخطورة",
        ["الكل", "مرتفعة", "متوسطة", "منخفضة"]
    )

    visible_rules = rules

    if severity_filter != "الكل":
        visible_rules = [
            rule for rule in rules
            if rule["severity"] == severity_filter
        ]

    st.write(f"عدد القواعد المعروضة: {len(visible_rules)}")

    for index, rule in enumerate(visible_rules, start=1):

        with st.expander(
            f"{index}. {rule['fault']} — {rule['severity']}"
        ):
            st.write("**الأعراض:**")
            for symptom in rule["symptoms"]:
                st.write("- " + symptom)

            st.write("**السبب:**", rule["cause"])
            st.write("**الحل:**", rule["solution"])


# صفحة نصائح الصيانة
elif page == "نصائح الصيانة":

    st.title("🛠️ نصائح صيانة السيارات")

    tips = [
        (
            "البطارية",
            "افحصي أقطاب البطارية وتوصيلاتها، "
            "وتابعي حالة الشحن بصورة دورية."
        ),
        (
            "المحرك",
            "تابعي أصوات المحرك واهتزازه، "
            "ولا تتجاهلي أي تغير مفاجئ."
        ),
        (
            "نظام التبريد",
            "راقبي مستوى سائل التبريد، "
            "ولا تفتحي غطاء الردياتير والمحرك ساخن."
        ),
        (
            "الفرامل",
            "افحصي الفرامل عند سماع صفير أو ملاحظة ضعف في الأداء."
        ),
        (
            "الإطارات",
            "راجعي ضغط الهواء وحالة الإطارات بانتظام."
        ),
        (
            "زيت المحرك",
            "اتبعي جدول تغيير الزيت الموصى به من الشركة المصنعة."
        )
    ]

    for title, description in tips:
        with st.expander(title):
            st.write(description)

    st.info(
        "هذه النصائح للتوعية العامة، "
        "والأعطال الخطيرة تحتاج إلى فحص فني متخصص."
    )


st.sidebar.divider()
st.sidebar.caption("AutoDoctor © 2026")
