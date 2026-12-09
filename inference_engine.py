
from knowledge_base import get_all_rules


def diagnose_all(selected_symptoms):

    rules = get_all_rules()
    selected = set(selected_symptoms)

    results = []

    for rule in rules:

        rule_symptoms = set(rule["symptoms"])
        matched = rule_symptoms.intersection(selected)

        if not matched:
            continue

        score = len(matched)
        percentage = (score / len(rule_symptoms)) * 100

        results.append({
            "diagnosis": rule["fault"],
            "cause": rule["cause"],
            "solution": rule["solution"],
            "severity": rule["severity"],
            "symptoms": rule["symptoms"],
            "matched": sorted(matched),
            "score": score,
            "percentage": round(percentage, 1)
        })

    results.sort(
        key=lambda x: (x["percentage"], x["score"]),
        reverse=True
    )

    return results[:3]


def diagnose(selected_symptoms):

    results = diagnose_all(selected_symptoms)

    if results:
        return results[0], results[0]["score"]

    return {
        "diagnosis": "لم يتم العثور على تشخيص مطابق",
        "cause": "السبب غير محدد",
        "solution": "يرجى اختيار أعراض أخرى أو استشارة فني متخصص",
        "severity": "غير محددة",
        "symptoms": [],
        "matched": [],
        "percentage": 0
    }, 0

