
import json
from pathlib import Path

INPUT_PATH = Path("data/processed/pages.json")
OUTPUT_PATH = Path("data/processed/chunks.json")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120


def create_chunks(pages):
    chunks = []
    chunk_id = 1

    for page in pages:
        text = page["text"]

        start = 0

        while start < len(text):
            end = min(start + CHUNK_SIZE, len(text))

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": chunk_id,
                    "page": page["page"],
                    "text": chunk_text
                })
                chunk_id += 1

            if end == len(text):
                break

            start = end - CHUNK_OVERLAP

    return chunks


if __name__ == "__main__":
    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        pages = json.load(file)

    chunks = create_chunks(pages)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)

    print("\n========== CAMPUS TRUTH AI ==========")
    print("Total document pages:", len(pages))
    print("Total chunks created:", len(chunks))
    print("Chunk size:", CHUNK_SIZE)
    print("Chunk overlap:", CHUNK_OVERLAP)
    print("Saved to:", OUTPUT_PATH)

    print("\n========== SAMPLE CHUNK ==========")
    print("Chunk ID:", chunks[0]["chunk_id"])
    print("PDF Page:", chunks[0]["page"])
    print("Text:", chunks[0]["text"][:400])

    print("\nChunking completed successfully!")
