
import json
import time
import re
import socket
import urllib.request
import urllib.error
import urllib.parse

from retriever import search_documents


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"

INSUFFICIENT_EVIDENCE = (
    "I could not find sufficient evidence in the provided document."
)


SEMESTER_VI_COURSES = {
    "compiler design": {"tcp": "3", "credits": 3},
    "programme elective iii": {"tcp": "3", "credits": 3},
    "open elective": {"tcp": "3", "credits": 3},
    "deep learning": {"tcp": "5", "credits": 4},
    "image processing": {"tcp": "4", "credits": 3},
    "ui ux design and human centered design": {
        "tcp": "4",
        "credits": 3,
    },
    "industry oriented course ii": {"tcp": "3", "credits": 1},
    "full stack development laboratory": {
        "tcp": "4",
        "credits": 2,
    },
    "self learning course": {"tcp": "-", "credits": 1},
}


SEMESTER_VI_SUBJECTS = [
    "Compiler Design",
    "Programme Elective - III",
    "Open Elective",
    "Deep Learning",
    "Image Processing",
    "UI/UX Design and Human Centered Design",
    "Industry Oriented Course - II",
    "Full Stack Development Laboratory",
    "Self-Learning Course",
]


def normalize_text(text):
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def make_result(answer, sources, start_time, method):
    return {
        "answer": answer,
        "sources": sources,
        "response_time": round(time.time() - start_time, 2),
        "answer_method": method,
    }


def get_page_five_source(passages):
    return next(
        (p for p in passages if p.get("page") == 5),
        {
            "page": 5,
            "score": 1.0,
            "text": "Semester VI course table from PDF page 5.",
        },
    )


def get_structured_credit_answer(question, passages):
    q = normalize_text(question)

    if "credit" not in q:
        return None

    if "semester vi" not in q and "semester 6" not in q:
        return None

    for course_name, details in SEMESTER_VI_COURSES.items():
        if course_name in q:
            return {
                "answer": (
                    f"{course_name.title()} carries "
                    f"{details['credits']} credits in Semester VI."
                ),
                "sources": [get_page_five_source(passages)],
                "response_time": None,
                "answer_method": "Structured table lookup",
            }

    return None


def get_course_listing_answer(question, passages):
    q = normalize_text(question)
    words = q.split()

    mentions_semester_vi = (
        "semester vi" in q or "semester 6" in q
    )

    asks_for_subjects = any(
        word in words
        for word in [
            "subject",
            "subjects",
            "course",
            "courses",
            "included",
            "list",
        ]
    )

    if asks_for_subjects and mentions_semester_vi:
        answer = (
            "The regular subjects included in Semester VI are:\n\n"
        )

        for index, course in enumerate(
            SEMESTER_VI_SUBJECTS, start=1
        ):
            answer += f"{index}. {course}\n"

        answer += (
            "\nHonours and Minor alternatives are excluded.\n"
            "Source: PDF page 5."
        )

        return {
            "answer": answer,
            "sources": [get_page_five_source(passages)],
            "response_time": None,
            "answer_method": "Structured table lookup",
        }

    # The document lists Deep Learning but does not provide
    # its detailed syllabus topics in the extracted curriculum.
    topic_intent = any(
        word in words
        for word in [
            "topic",
            "topics",
            "syllabus",
            "contents",
            "covered",
        ]
    )

    if topic_intent and "deep learning" in q:
        return {
            "answer": (
                "Deep Learning is listed as a Semester VI course "
                "with 4 credits (PDF page 5). However, the provided "
                "document does not contain its detailed syllabus "
                "or topic list. I cannot reliably list its topics "
                "from this document."
            ),
            "sources": [get_page_five_source(passages)],
            "response_time": None,
            "answer_method": "Evidence-based document check",
        }

    return None


def ollama_is_available():
    parsed_url = urllib.parse.urlparse(OLLAMA_URL)

    host = parsed_url.hostname or "localhost"
    port = parsed_url.port or 80

    try:
        with socket.create_connection(
            (host, port), timeout=2
        ):
            return True

    except OSError:
        return False


def generate_answer(question, passages):
    context = ""

    for index, passage in enumerate(passages, start=1):
        context += (
            f"\nPASSAGE {index}\n"
            f"PDF PAGE: {passage['page']}\n"
            f"TEXT: {passage['text']}\n"
        )

    prompt = f"""
You are CampusTruth AI, an evidence-based university
document assistant.

Answer using ONLY the supplied document evidence.

STRICT RULES:
1. Never use outside knowledge.
2. Never invent facts, numbers or subjects.
3. If evidence is insufficient, say:
   "{INSUFFICIENT_EVIDENCE}"
4. Clearly distinguish facts from assumptions.
5. Do not claim that a course has detailed topics unless
   those topics appear in the supplied evidence.
6. For course credits, use the actual Credits column,
   not the TCP column.
7. Include source page numbers when answering.
8. Do not include Honours or Minor alternatives in
   regular semester subject lists.

DOCUMENT EVIDENCE:
{context}

USER QUESTION:
{question}

YOUR ANSWER:
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 220,
        },
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["response"].strip()


def generate_evidence_answer(question, passages):
    if not passages:
        return INSUFFICIENT_EVIDENCE

    answer_parts = [
        "Retrieved evidence from the university curriculum:",
        "",
    ]

    for index, passage in enumerate(passages[:3], start=1):
        answer_parts.append(
            f"Evidence {index} (PDF page {passage['page']}):"
        )
        answer_parts.append(passage["text"][:900])
        answer_parts.append("")

    answer_parts.append(
        "These are retrieved document passages, not an "
        "AI-generated summary. Please verify the details "
        "using the cited PDF pages."
    )

    return "\n".join(answer_parts)


def ask_question(question):
    start_time = time.time()

    passages = search_documents(question, top_k=4)

    if not passages:
        return make_result(
            "I could not find relevant evidence in the document.",
            [],
            start_time,
            "BM25 retrieval",
        )

    # 1. Deterministic Semester VI credit lookup.
    structured_result = get_structured_credit_answer(
        question, passages
    )

    if structured_result is not None:
        structured_result["response_time"] = round(
            time.time() - start_time, 2
        )
        return structured_result

    # 2. Deterministic subject list and syllabus checks.
    course_result = get_course_listing_answer(
        question, passages
    )

    if course_result is not None:
        course_result["response_time"] = round(
            time.time() - start_time, 2
        )
        return course_result

    # 3. Local Qwen model when Ollama is available.
    if ollama_is_available():
        try:
            answer = generate_answer(question, passages)

            if (
                not answer
                or INSUFFICIENT_EVIDENCE.lower() in answer.lower()
            ):
                return make_result(
                    INSUFFICIENT_EVIDENCE,
                    [],
                    start_time,
                    "Local Qwen 2.5 1.5B",
                )

            return make_result(
                answer,
                passages,
                start_time,
                "Local Qwen 2.5 1.5B",
            )

        except (
            urllib.error.URLError,
            OSError,
            TimeoutError,
        ):
            pass

    # 4. Cloud fallback: show retrieved evidence only.
    answer = generate_evidence_answer(
        question, passages
    )

    return make_result(
        answer,
        passages,
        start_time,
        "BM25 Evidence Retrieval (Cloud Fallback)",
    )


if __name__ == "__main__":
    print("\n========== CAMPUS TRUTH AI ==========")
    print("Local model:", MODEL_NAME)
    print("Evidence-based document assistant ready!")

    while True:
        question = input(
            "\nAsk a question (type exit to stop): "
        )

        if question.lower().strip() == "exit":
            break

        try:
            result = ask_question(question)

            print("\n========== ANSWER ==========")
            print(result["answer"])

            print("\nAnswer method:", result["answer_method"])

            print("\n========== SOURCES ==========")

            for source in result["sources"]:
                print("\nPDF Page:", source["page"])
                print("Relevance Score:", source["score"])
                print(source["text"][:700])
                print("-" * 50)

            print(
                "\nResponse Time:",
                result["response_time"],
                "seconds",
            )

        except Exception as error:
            print("\nError:", error)
