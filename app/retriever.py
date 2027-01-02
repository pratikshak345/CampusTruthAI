
import json
import re
import math
from pathlib import Path
from collections import Counter

CHUNKS_PATH = Path("data/processed/chunks.json")

STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an", "and",
    "or", "of", "in", "to", "for", "on", "with", "what",
    "which", "who", "how", "does", "do", "can", "explain",
    "tell", "me", "about", "this", "that", "their"
}


def tokenize(text):
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [word for word in words if word not in STOP_WORDS]


def load_chunks():
    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def search_documents(query, top_k=5):
    chunks = load_chunks()
    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    documents = [tokenize(chunk["text"]) for chunk in chunks]
    total_documents = len(documents)

    if total_documents == 0:
        return []

    average_length = sum(len(doc) for doc in documents) / total_documents

    if average_length == 0:
        return []

    # Calculate document frequency for BM25.
    document_frequency = Counter()

    for document in documents:
        for word in set(document):
            document_frequency[word] += 1

    k1 = 1.5
    b = 0.75
    results = []

    # Detect an explicitly requested semester.
    semester_match = re.search(
        r"\bsemester\s*[-–—]?\s*([IVXLCDM]+)\b",
        query,
        re.IGNORECASE
    )

    requested_semester = (
        semester_match.group(1).upper()
        if semester_match else None
    )

    # Score each document using BM25.
    for index, document in enumerate(documents):
        word_counts = Counter(document)
        document_length = len(document)
        score = 0

        for word in query_tokens:
            frequency = word_counts[word]

            if frequency == 0:
                continue

            df = document_frequency[word]

            idf = math.log(
                1 + (total_documents - df + 0.5) / (df + 0.5)
            )

            denominator = frequency + k1 * (
                1 - b + b * document_length / average_length
            )

            score += idf * (
                frequency * (k1 + 1) / denominator
            )

        if score > 0:

            # Boost passages with the exact requested semester heading.
            if requested_semester:
                heading_match = re.search(
                    r"\bSemester\s*[-–—]?\s*([IVXLCDM]+)\b",
                    chunks[index]["text"],
                    re.IGNORECASE
                )

                if heading_match:
                    document_semester = heading_match.group(1).upper()

                    if document_semester == requested_semester:
                        score += 10
                    else:
                        score *= 0.1

            # Reduce the ranking of very short heading-only passages.
            text_length = len(chunks[index]["text"].strip())

            if text_length < 120:
                score *= 0.25

            results.append({
                "chunk_id": chunks[index]["chunk_id"],
                "page": chunks[index]["page"],
                "score": round(score, 4),
                "text": chunks[index]["text"]
            })

    # Sort by relevance score, highest first.
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":

    print("\n========== CAMPUS TRUTH AI ==========")
    print("Document search engine is ready!")

    while True:
        query = input("\nAsk a question (type exit to stop): ")

        if query.lower().strip() == "exit":
            break

        results = search_documents(query)

        if not results:
            print("\nNo relevant passages found.")
            continue

        print("\n========== SEARCH RESULTS ==========")

        for result in results:
            print("\nChunk ID:", result["chunk_id"])
            print("PDF Page:", result["page"])
            print("Relevance Score:", result["score"])
            print("Passage:")
            print(result["text"][:700])
            print("-" * 50)
