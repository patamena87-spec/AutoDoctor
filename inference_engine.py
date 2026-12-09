# inference_engine.py

import sys
import arabic_reshaper
from bidi.algorithm import get_display

from knowledge_base import get_all_rules

sys.stdout.reconfigure(encoding="utf-8")


def print_arabic(text):
    reshaped_text = arabic_reshaper.reshape(str(text))
    bidi_text = get_display(reshaped_text)
    print(bidi_text)


def diagnose(selected_symptoms):

    rules = get_all_rules()

    best_rule = None
    best_score = 0

    for rule in rules:

        rule_symptoms = set(rule["symptoms"])
        selected = set(selected_symptoms)

        score = len(rule_symptoms.intersection(selected))

        if score > best_score:
            best_score = score
            best_rule = rule

    if best_rule is not None:

        result = {
            "diagnosis": best_rule["fault"],
            "cause": best_rule["cause"],
            "solution": best_rule["solution"],
            "severity": best_rule["severity"],
            "symptoms": best_rule["symptoms"]
        }

        return result, best_score

    result = {
        "diagnosis": "لم يتم العثور على تشخيص مطابق",
        "cause": "السبب غير محدد",
        "solution": "يرجى اختيار أعراض أخرى أو استشارة فني متخصص",
        "severity": "غير محددة",
        "symptoms": []
    }

    return result, 0


if __name__ == "__main__":

    print("=" * 40)
    print("AutoDoctor - Inference Engine")
    print("=" * 40)

    test_symptoms = [
        "المحرك لا يعمل",
        "صوت تكتكة عند التشغيل"
    ]

    result, score = diagnose(test_symptoms)

    print_arabic("الأعراض المختارة:")
    for symptom in test_symptoms:
        print_arabic(symptom)

    print_arabic("التشخيص: " + result["diagnosis"])
    print_arabic("السبب: " + result["cause"])
    print_arabic("الحل: " + result["solution"])
    print_arabic("درجة الخطورة: " + result["severity"])
    print_arabic("درجة التطابق: " + str(score))

    print("=" * 40)