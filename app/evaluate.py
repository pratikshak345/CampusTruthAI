
import json
import csv
import time
import psutil
from pathlib import Path
from qa_engine import ask_question

BASE_DIR = Path(__file__).resolve().parent.parent
QUESTIONS_FILE = BASE_DIR / "evaluation" / "questions.json"
RESULTS_FILE = BASE_DIR / "results" / "improved_results.csv"

RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
    questions = json.load(file)

process = psutil.Process()
memory_before = process.memory_info().rss / (1024 * 1024)

results = []
correct_count = 0
total_time = 0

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
        response_time = result["response_time"]
        pages = ", ".join(
            str(source["page"]) for source in result["sources"]
        )

        # Initial automatic assessment.
        if category == "unanswerable":
            is_correct = (
                "could not find sufficient evidence" in answer.lower()
                or "could not find relevant evidence" in answer.lower()
            )
        else:
            is_correct = False

        total_time += response_time

        print("Answer:", answer)
        print("Source pages:", pages or "None")
        print("Response time:", response_time, "seconds")

    except Exception as error:
        answer = "ERROR: " + str(error)
        response_time = round(time.time() - start, 2)
        pages = ""
        is_correct = False
        total_time += response_time
        print(answer)

    if is_correct:
        correct_count += 1

    results.append({
        "id": item.get("id", index),
        "type": category,
        "question": question,
        "expected_answer": expected,
        "actual_answer": answer,
        "source_pages": pages,
        "response_time_seconds": response_time,
        "auto_correct": is_correct
    })

    # Save progress after every question.
    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

memory_after = process.memory_info().rss / (1024 * 1024)

average_time = total_time / len(questions) if questions else 0
accuracy = (correct_count / len(questions) * 100) if questions else 0

print("\n========== EVALUATION SUMMARY ==========")
print("Questions completed:", len(results))
print("Automatically verified correct:", correct_count)
print("Initial automatic score:", round(accuracy, 2), "%")
print("Average response time:", round(average_time, 2), "seconds")
print("Python process memory before:", round(memory_before, 2), "MB")
print("Python process memory after:", round(memory_after, 2), "MB")
print("Results saved to:", RESULTS_FILE)
print("\nNote: Answerable questions require manual correctness review.")
