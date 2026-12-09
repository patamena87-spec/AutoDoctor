# knowledge_base.py

import sys
import arabic_reshaper
from bidi.algorithm import get_display

sys.stdout.reconfigure(encoding="utf-8")


def print_arabic(text):
    reshaped_text = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped_text)
    print(bidi_text)


RULES = [
    {
        "fault": "ضعف البطارية",
        "symptoms": [
            "المحرك لا يعمل",
            "صوت تكتكة عند التشغيل",
            "الإضاءة ضعيفة"
        ],
        "cause": "ضعف شحن البطارية أو تلفها",
        "solution": "افحص البطارية والأقطاب ثم اشحنها أو استبدلها",
        "severity": "متوسطة"
    },
    {
        "fault": "عطل الدينامو",
        "symptoms": [
            "الإضاءة ضعيفة",
            "ظهور علامة البطارية",
            "السيارة تتوقف أثناء القيادة"
        ],
        "cause": "الدينامو لا يشحن البطارية بصورة صحيحة",
        "solution": "افحص الدينامو ودائرة الشحن",
        "severity": "مرتفعة"
    },
    {
        "fault": "تلف شمعات الإشعال",
        "symptoms": [
            "اهتزاز المحرك",
            "تقطيع أثناء القيادة",
            "صوت غير طبيعي من المحرك"
        ],
        "cause": "تلف أو اتساخ شمعات الإشعال",
        "solution": "افحص شمعات الإشعال وملفاتها",
        "severity": "متوسطة"
    },
    {
        "fault": "مشكلة في نظام التبريد",
        "symptoms": [
            "ارتفاع درجة حرارة المحرك",
            "نقص سائل التبريد",
            "دخان أبيض من العادم"
        ],
        "cause": "تسريب أو خلل في نظام التبريد",
        "solution": "افحص الردياتير والخراطيم وسائل التبريد",
        "severity": "مرتفعة"
    },
    {
        "fault": "انسداد فلتر الهواء",
        "symptoms": [
            "دخان أسود من العادم",
            "زيادة استهلاك الوقود",
            "ضعف أداء المحرك"
        ],
        "cause": "انسداد فلتر الهواء أو خلل خليط الوقود",
        "solution": "افحص فلتر الهواء ونظام الوقود",
        "severity": "متوسطة"
    },
    {
        "fault": "ضعف مضخة الوقود",
        "symptoms": [
            "المحرك لا يعمل",
            "السيارة تتوقف أثناء القيادة",
            "تقطيع أثناء القيادة"
        ],
        "cause": "ضعف ضغط الوقود",
        "solution": "افحص ضغط الوقود ومضخة الوقود",
        "severity": "مرتفعة"
    },
    {
        "fault": "مشكلة في الفرامل",
        "symptoms": [
            "صوت صفير عند الفرملة",
            "ضعف الفرامل",
            "اهتزاز الإطارات"
        ],
        "cause": "تآكل تيل الفرامل أو مشكلة في النظام",
        "solution": "افحص الفرامل والإطارات فورًا",
        "severity": "مرتفعة"
    },
    {
        "fault": "مشكلة في ناقل الحركة",
        "symptoms": [
            "صعوبة تغيير السرعات",
            "صوت غير طبيعي من ناقل الحركة"
        ],
        "cause": "خلل في ناقل الحركة أو زيت الفتيس",
        "solution": "افحص زيت ناقل الحركة لدى فني متخصص",
        "severity": "مرتفعة"
    },
    {
        "fault": "مشكلة في التكييف",
        "symptoms": [
            "ضعف التكييف",
            "هواء غير بارد",
            "ثقل عجلة القيادة"
        ],
        "cause": "خلل في نظام التكييف أو التوجيه",
        "solution": "افحص نظام التكييف والتوجيه",
        "severity": "متوسطة"
    }
]


def get_all_rules():
    return RULES


def get_all_symptoms():
    symptoms = set()

    for rule in RULES:
        symptoms.update(rule["symptoms"])

    return sorted(symptoms)


def get_rule_by_fault(fault):
    for rule in RULES:
        if rule["fault"] == fault:
            return rule

    return None


def get_rules_by_severity(severity):
    return [
        rule for rule in RULES
        if rule["severity"] == severity
    ]


def validate_rules():
    errors = []

    required_fields = [
        "fault",
        "symptoms",
        "cause",
        "solution",
        "severity"
    ]

    for index, rule in enumerate(RULES, start=1):

        for field in required_fields:
            if field not in rule:
                errors.append(
                    f"القاعدة رقم {index}: الحقل {field} غير موجود"
                )

        if not rule.get("symptoms"):
            errors.append(
                f"القاعدة رقم {index}: لا تحتوي على أعراض"
            )

        if rule.get("severity") not in [
            "منخفضة", "متوسطة", "مرتفعة"
        ]:
            errors.append(
                f"القاعدة رقم {index}: درجة الخطورة غير صحيحة"
            )

    if len(RULES) != 9:
        errors.append("عدد القواعد يجب أن يكون 9")

    if len(get_all_symptoms()) != 22:
        errors.append(
            f"عدد الأعراض الحالي {len(get_all_symptoms())} وليس 22"
        )

    return errors


if __name__ == "__main__":

    print("=" * 40)
    print_arabic("AutoDoctor - قاعدة المعرفة")
    print_arabic(f"عدد القواعد: {len(get_all_rules())}")
    print_arabic(f"عدد الأعراض: {len(get_all_symptoms())}")

    errors = validate_rules()

    if not errors:
        print_arabic("صحة القواعد: لا توجد أخطاء")
    else:
        print_arabic("صحة القواعد: توجد أخطاء")

        for error in errors:
            print_arabic(error)

    print("=" * 40)