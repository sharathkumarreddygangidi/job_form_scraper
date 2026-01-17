from playwright.sync_api import sync_playwright
import json

URL = "https://www.careers-page.com/veersa-technologies/job/LR83489X/apply"

def clean_text(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    return lines[0] if lines else "Unlabeled Question"


def scrape_form():
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(URL, timeout=60000)

        page.wait_for_timeout(8000)

        fields = page.query_selector_all("input, textarea, select")

        for field in fields:
            try:
                tag = field.evaluate("el => el.tagName.toLowerCase()")
                field_type = field.get_attribute("type") or tag

                # 🔑 MAIN FIX: get nearest visible container text
                container = field.evaluate_handle("""
                    el => el.closest('div, section, fieldset')
                """)

                question_text = "Unlabeled Question"
                if container:
                    text = container.inner_text()
                    if text:
                        question_text = clean_text(text)

                options = []
                if tag == "select":
                    for opt in field.query_selector_all("option"):
                        value = opt.inner_text().strip()
                        if value:
                            options.append(value)

                results.append({
    "question": question_text,
    "type": field_type,
    "options": options,
    "placeholder": field.get_attribute("placeholder"),
    "name": field.get_attribute("name"),
    "id": field.get_attribute("id"),
    "aria": field.get_attribute("aria-label")
})

            except:
                continue

        browser.close()

    return results


if __name__ == "__main__":
    data = scrape_form()

    with open("questions_raw.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print("✅ Raw extraction completed (questions_raw.json created)")
