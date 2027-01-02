
import json
import csv
import time
import psutil
from pathlib import Path
from qa_engine import ask_question

BASE_DIR = Path(__file__).resolve().parent.parent
QUESTIONS_FILE = BASE_DIR / "evaluation" / "questions.json"
RESULTS_FILE = BASE_DIR / "results" / "final_evaluation.csv"
SUMMARY_FILE = BASE_DIR / "results" / "evaluation_summary.csv"

with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
    questions = json.load(file)

process = psutil.Process()
memory_before = process.memory_info().rss / (1024 * 1024)

results = []
total_time = 0.0
refusals_correct = 0
unanswerable_count = 0

print("\n========== CAMPUS TRUTH AI EVALUATION ==========")
print("Total questions:", len(questions))

for index, item in enumerate(questions, start=1):
    question = item["question"]
    expected = item.get("expected_answer", "")
    category = item.get("type", "unknown")

    print(f"\n[{index}/{len(questions)}] {category.upper()}")
    print("Question:", question)

    start = time.time()

    try:
        result = ask_question(question)
        answer = result["answer"]
        response_time = float(result["response_time"])
        pages = ", ".join(
            str(source["page"]) for source in result.get("sources", [])
        )

        is_refusal = (
            "could not find sufficient evidence" in answer.lower()
            or "could not find relevant evidence" in answer.lower()
        )

        if category == "unanswerable":
            unanswerable_count += 1
            refusal_correct = is_refusal
            if refusal_correct:
                refusals_correct += 1
            review_status = "AUTO_CORRECT" if refusal_correct else "MANUAL_REVIEW"
        else:
            refusal_correct = ""
            review_status = "MANUAL_REVIEW"

        total_time += response_time

        print("Answer:", answer)
        print("Source pages:", pages or "None")
        print("Response time:", response_time)
        print("Review status:", review_status)

    except Exception as error:
        answer = "ERROR: " + str(error)
        response_time = round(time.time() - start, 2)
        pages = ""
        refusal_correct = ""
        review_status = "ERROR"
        total_time += response_time
        print(answer)

    results.append({
        "id": item.get("id", index),
        "type": category,
        "question": question,
        "expected_answer": expected,
        "actual_answer": answer,
        "source_pages": pages,
        "response_time_seconds": response_time,
        "refusal_correct": refusal_correct,
        "manual_review_status": review_status
    })

    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

memory_after = process.memory_info().rss / (1024 * 1024)
average_time = total_time / len(questions) if questions else 0

refusal_accuracy = (
    refusals_correct / unanswerable_count * 100
    if unanswerable_count else 0
)

summary = [
    {"metric": "Total questions", "value": len(questions)},
    {"metric": "Unanswerable questions", "value": unanswerable_count},
    {"metric": "Correct refusals", "value": refusals_correct},
    {"metric": "Unanswerable refusal accuracy (%)", "value": round(refusal_accuracy, 2)},
    {"metric": "Answerable questions requiring manual review",
     "value": sum(1 for q in questions if q.get("type") != "unanswerable")},
    {"metric": "Average response time (seconds)", "value": round(average_time, 2)},
    {"metric": "Python memory before (MB)", "value": round(memory_before, 2)},
    {"metric": "Python memory after (MB)", "value": round(memory_after, 2)}
]

with open(SUMMARY_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=["metric", "value"])
    writer.writeheader()
    writer.writerows(summary)

print("\n========== FINAL EVALUATION SUMMARY ==========")
for item in summary:
    print(item["metric"] + ":", item["value"])

print("\nDetailed results:", RESULTS_FILE)
print("Summary:", SUMMARY_FILE)
print("\nAnswerable questions are marked MANUAL_REVIEW.")
