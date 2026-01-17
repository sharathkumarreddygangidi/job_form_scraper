from playwright.sync_api import sync_playwright
import json

URL = "https://www.careers-page.com/veersa-technologies/job/LR83489X/apply"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto(URL, timeout=60000)

    page.wait_for_timeout(8000)

    # 🔑 Try to locate the main application form container
    text_blocks = page.evaluate("""
        () => {
            // Common form containers used by ATS systems
            const form =
                document.querySelector('form') ||
                document.querySelector('[role="form"]') ||
                document.querySelector('[class*="application"]') ||
                document.querySelector('[class*="apply"]');

            if (!form) return [];

            const elements = Array.from(
                form.querySelectorAll('label, span, p, h1, h2, h3')
            );

            return elements
                .map(el => el.innerText.trim())
                .filter(t =>
                    t.length > 0 &&
                    t.length < 150 &&
                    !t.toLowerCase().includes('apply') &&
                    !t.toLowerCase().includes('job opening')
                );
        }
    """)

    browser.close()

with open("form_text_blocks.json", "w", encoding="utf-8") as f:
    json.dump(text_blocks, f, indent=2, ensure_ascii=False)

print("✅ CLEAN form_text_blocks.json created")
