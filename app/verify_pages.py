
import json
from pathlib import Path

INPUT_PATH = Path("data/processed/pages.json")

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    pages = json.load(file)

search_terms = [
    "Deep Learning",
    "Programme Outcomes",
    "Program Specific Outcomes"
]

print("\n========== EVALUATION ANSWER VERIFICATION ==========")

for term in search_terms:
    print(f"\n\nSEARCH TERM: {term}")
    found = False

    for page in pages:
        if term.lower() in page["text"].lower():
            print(f"\nPDF PAGE: {page['page']}")
            print(page["text"][:2500])
            found = True

    if not found:
        print("Term not found.")

