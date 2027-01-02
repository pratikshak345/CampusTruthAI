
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
    "tell", "me", "about", "this", "that", "their",
    "topics", "topic", "covered", "include", "includes",
    "included", "course", "courses", "please", "give",
    "show", "list", "describe", "provide"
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

    documents = [
        tokenize(chunk["text"])
        for chunk in chunks
    ]

    total_documents = len(documents)

    if total_documents == 0:
        return []

    average_length = (
        sum(len(doc) for doc in documents) / total_documents
    )

    if average_length == 0:
        return []

    # Document frequency for BM25.
    document_frequency = Counter()

    for document in documents:
        for word in set(document):
            document_frequency[word] += 1

    k1 = 1.5
    b = 0.75

    results = []

    query_lower = query.lower()

    # Detect a requested semester.
    semester_match = re.search(
        r"\bsemester\s*[-–—]?\s*([IVXLCDM]+|[0-9]+)\b",
        query,
        re.IGNORECASE
    )

    requested_semester = (
        semester_match.group(1).upper()
        if semester_match else None
    )

    # Detect questions asking for course topics or syllabus.
    topic_intent = any(
        word in query_lower
        for word in [
            "topic", "topics", "syllabus", "content",
            "contents", "unit", "units", "covered"
        ]
    )

    # Detect multiword subject phrases.
    subject_phrases = []

    for phrase in [
        "deep learning",
        "image processing",
        "compiler design",
        "full stack development",
        "computer networks",
        "machine learning",
        "artificial intelligence"
    ]:

        if phrase in query_lower:
            subject_phrases.append(phrase)

    # Calculate BM25 and additional relevance signals.
    for index, document in enumerate(documents):

        chunk = chunks[index]
        original_text = chunk["text"]
        text_lower = original_text.lower()

        word_counts = Counter(document)
        document_length = len(document)

        score = 0.0

        # Standard BM25.
        for word in query_tokens:

            frequency = word_counts[word]

            if frequency == 0:
                continue

            df = document_frequency[word]

            idf = math.log(
                1 + (
                    total_documents - df + 0.5
                ) / (df + 0.5)
            )

            denominator = frequency + k1 * (
                1 - b + b * document_length / average_length
            )

            score += idf * (
                frequency * (k1 + 1) / denominator
            )

        if score <= 0:
            continue

        # Strong boost for exact subject phrase.
        for phrase in subject_phrases:

            if phrase in text_lower:
                score += 20

            else:
                # Penalize passages mentioning only one
                # of the subject words.
                score *= 0.25

        # Semester matching.
        if requested_semester:

            heading_match = re.search(
                r"\bSemester\s*[-–—]?\s*([IVXLCDM]+|[0-9]+)\b",
                original_text,
                re.IGNORECASE
            )

            if heading_match:

                document_semester = heading_match.group(1).upper()

                if document_semester == requested_semester:
                    score += 10
                else:
                    score *= 0.1

        # Prefer syllabus and unit descriptions for topic questions.
        if topic_intent:

            syllabus_markers = [
                "unit i",
                "unit ii",
                "unit iii",
                "unit iv",
                "unit v",
                "course contents",
                "course objectives",
                "learning outcomes",
                "syllabus",
                "neural network",
                "convolutional",
                "recurrent"
            ]

            if any(
                marker in text_lower
                for marker in syllabus_markers
            ):
                score += 8

            # A credit table is useful for credit questions,
            # but not ideal for explaining course topics.
            if (
                "credits" in text_lower
                and "tcp" in text_lower
                and "deep learning" in text_lower
            ):
                score *= 0.5

        # Penalize very short chunks.
        text_length = len(original_text.strip())

        if text_length < 120:
            score *= 0.25

        results.append({
            "chunk_id": chunk["chunk_id"],
            "page": chunk["page"],
            "score": round(score, 4),
            "text": original_text
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":

    print("\n========== CAMPUS TRUTH AI ==========")
    print("Improved BM25 document retrieval ready!")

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
