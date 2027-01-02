
import json
import time
import re
import urllib.request
import urllib.error

from retriever import search_documents

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"


# Structured Semester VI course data extracted from PDF page 5.
# TCP and Credits are stored separately.

SEMESTER_VI_COURSES = {
    "compiler design": {"tcp": "3", "credits": 3},
    "programme elective iii": {"tcp": "3", "credits": 3},
    "open elective": {"tcp": "3", "credits": 3},
    "deep learning": {"tcp": "5", "credits": 4},
    "image processing": {"tcp": "4", "credits": 3},
    "ui ux design and human centered design": {
        "tcp": "4", "credits": 3
    },
    "industry oriented course ii": {"tcp": "3", "credits": 1},
    "full stack development laboratory": {
        "tcp": "4", "credits": 2
    },
    "self learning course": {"tcp": "-", "credits": 1},
}


SEMESTER_VI_EVIDENCE = """
STRUCTURED TABLE: SEMESTER VI
SOURCE: PDF PAGE 5

Course Name | TCP | Credits
Compiler Design | 3 | 3
Programme Elective - III | 3 | 3
Open Elective | 3 | 3
Deep Learning | 5 | 4
Image Processing | 4 | 3
UI/UX Design and Human Centered Design | 4 | 3
Industry Oriented Course - II | 3 | 1
Full Stack Development Laboratory | 4 | 2
Self-Learning Course | - | 1

TCP and Credits are separate columns.
The third column contains the actual Credits value.
Honours and Minor alternatives are separate.
"""


def normalize_text(text):
    text = text.lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def get_structured_credit_answer(question, passages):
    """
    Looks up exact Semester VI credits from the normalized table.
    This is a deterministic table lookup, not an LLM-generated answer.
    """

    question_lower = normalize_text(question)

    if "credit" not in question_lower:
        return None

    if "semester vi" not in question_lower and "semester 6" not in question_lower:
        return None

    for course_name, details in SEMESTER_VI_COURSES.items():

        if course_name in question_lower:

            credits = details["credits"]

            source_text = (
                f"Semester VI | Course: {course_name.title()} | "
                f"TCP: {details['tcp']} | Credits: {credits} | "
                f"Source: PDF page 5."
            )

            # Prefer the retrieved original PDF passage for evidence.
            page_five_sources = [
                passage for passage in passages
                if passage["page"] == 5
            ]

            if page_five_sources:
                sources = page_five_sources[:1]
            else:
                sources = [{
                    "page": 5,
                    "score": 1.0,
                    "text": source_text
                }]

            return {
                "answer": (
                    f"{course_name.title()} carries "
                    f"{credits} credits in Semester VI."
                ),
                "sources": sources,
                "response_time": None,
                "answer_method": "Structured table lookup"
            }

    return None


def generate_answer(question, passages):

    context = ""

    for i, passage in enumerate(passages, start=1):
        context += (
            f"\nPASSAGE {i}\n"
            f"PDF PAGE: {passage['page']}\n"
            f"TEXT: {passage['text']}\n"
        )

    question_lower = question.lower()

    if (
        "semester vi" in question_lower
        or "semester 6" in question_lower
        or "image processing" in question_lower
        or "deep learning" in question_lower
    ):
        context += "\n" + SEMESTER_VI_EVIDENCE

    prompt = f"""
You are CampusTruth AI, an evidence-based university
document assistant.

Answer using ONLY the supplied document evidence.

STRICT RULES:
1. Never use outside knowledge.
2. Never invent facts, numbers or subjects.
3. Give clear and concise answers.
4. Use the supplied PDF evidence.
5. If evidence is insufficient, say:
   "I could not find sufficient evidence in the provided document."

CURRICULUM RULES:
6. Prefer structured table evidence when available.
7. TCP and Credits are different columns.
8. Never report TCP as Credits.
9. For subject-list questions, list regular semester courses.
10. Do not include Honours or Minor alternatives.
11. Do not add unrelated subjects from other semesters.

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
            "num_predict": 220
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["response"].strip()


def ask_question(question):

    start_time = time.time()

    passages = search_documents(question, top_k=4)

    if not passages:
        return {
            "answer": "I could not find relevant evidence in the document.",
            "sources": [],
            "response_time": round(time.time() - start_time, 2),
            "answer_method": "BM25 retrieval"
        }

    # Use structured lookup for exact Semester VI credit questions.
    structured_result = get_structured_credit_answer(
        question, passages
    )

    if structured_result is not None:
        structured_result["response_time"] = round(
            time.time() - start_time, 2
        )
        return structured_result

    # Use local Qwen for other questions.
    answer = generate_answer(question, passages)

    response_time = round(time.time() - start_time, 2)

    if "could not find sufficient evidence" in answer.lower():
        passages = []

    return {
        "answer": answer,
        "sources": passages,
        "response_time": response_time,
        "answer_method": "Local Qwen 2.5 1.5B"
    }


if __name__ == "__main__":

    print("\n========== CAMPUS TRUTH AI ==========")
    print("Local model:", MODEL_NAME)
    print("Evidence-based document assistant ready!")

    while True:

        question = input("\nAsk a question (type exit to stop): ")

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
                print("Supporting Passage:")
                print(source["text"][:700])
                print("-" * 50)

            print(
                "\nResponse Time:",
                result["response_time"],
                "seconds"
            )

        except urllib.error.URLError as error:
            print("\nOllama connection error:", error)

        except Exception as error:
            print("\nError:", error)
