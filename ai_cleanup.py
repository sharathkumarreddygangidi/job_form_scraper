import json
import re

with open("questions.json", "r", encoding="utf-8") as f:
    fields = json.load(f)


def normalize_question(text):
    if not text:
        return None

    text = text.strip()

    # ignore decoration-only labels
    if text in ["*", "Unlabeled Question"]:
        return None

    # clean required markers
    text = re.sub(r"\s*\*\s*$", "", text)
    text = re.sub(r"\s*:\s*$", "", text)

    if len(text) < 2:
        return None

    return text


def infer_question(field):
    sources = [
        field.get("question"),
        field.get("placeholder"),
        field.get("aria"),
        field.get("name"),
        field.get("id"),
        field.get("autocomplete")
    ]

    text = " ".join([str(s) for s in sources if s]).lower()
    options = " ".join(field.get("options", [])).lower()
    field_type = field.get("type")

    # 🔹 Personal details (HIGH CONFIDENCE)
    if "first" in text and "name" in text:
        return "First Name"
    if "last" in text and "name" in text:
        return "Last Name"
    if "full" in text and "name" in text:
        return "Full Name"
    if "email" in text:
        return "Email Address"
    if "phone" in text or "mobile" in text or "tel" in text:
        return "Phone Number"

    # 🔹 Salary (already working)
    if field_type == "number" and any(k in text for k in ["salary", "ctc", "pay"]):
        return "Salary / CTC Amount"

    if field_type == "select":
        if any(k in options for k in ["rupee", "dollar", "eur", "usd"]):
            return "Salary Currency"
        if any(k in options for k in ["monthly", "yearly", "hourly"]):
            return "Salary Type"
        if "notice" in options:
            return "Notice Period"

    # 🔹 File uploads
    if field_type == "file" and any(k in text for k in ["resume", "cv"]):
        return "Upload Resume"

    return None
def deduplicate(fields):
    unique = []
    seen = set()

    for f in fields:
        key = (
            f["question"],
            f["type"],
            tuple([o.strip() for o in f.get("options", [])])
        )
        if key not in seen:
            seen.add(key)
            unique.append(f)

    return unique

cleaned = []

for field in fields:
    question = normalize_question(field.get("question"))

    if not question:
        # 🔑 fallback to inference
        question = infer_question(field)

    # ❗ if we cannot infer safely → skip
    if not question:
        continue

    cleaned.append({
        "question": question,
        "type": field.get("type"),
        "options": field.get("options", [])
    })


with open("questions_final.json", "w", encoding="utf-8") as f:
    json.dump(cleaned, f, indent=4, ensure_ascii=False)

print("✅ Final clean questions generated → questions_final.json")
