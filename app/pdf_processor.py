
import fitz
import json
from pathlib import Path

PDF_PATH = Path("data/documents/anna_university_ai_ds.pdf")
OUTPUT_PATH = Path("data/processed/pages.json")


def extract_pages(pdf_path):
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    document = fitz.open(pdf_path)
    pages = []

    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text("text").strip()

        if page_text:
            pages.append({
                "page": page_number,
                "text": page_text
            })

    total_pages = len(document)
    document.close()

    return pages, total_pages


if __name__ == "__main__":
    pages, total_pages = extract_pages(PDF_PATH)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(pages, file, ensure_ascii=False, indent=2)

    print("\n========== CAMPUS TRUTH AI ==========")
    print("PDF pages:", total_pages)
    print("Extracted pages:", len(pages))
    print("Saved to:", OUTPUT_PATH)
    print("JSON file size:", OUTPUT_PATH.stat().st_size, "bytes")
    print("\nPage extraction and JSON saving completed!")
