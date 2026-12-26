
import asyncio
import csv
import re
import sys
import time
from pathlib import Path

# Make the project root available for imports
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.assistant import (
    classify_question,
    answer_question
)

from evaluation_cases import EVALUATION_CASES

# Validate evaluation case IDs
test_ids = [case["id"] for case in EVALUATION_CASES]

duplicate_ids = [
    test_id for test_id in set(test_ids)
    if test_ids.count(test_id) > 1
]

if duplicate_ids:
    raise ValueError(
        f"Duplicate evaluation test IDs found: {duplicate_ids}"
    )
print("\nEvaluation case IDs:")

for case in EVALUATION_CASES:
    print(case["id"])

print(f"\nTotal cases: {len(EVALUATION_CASES)}")

if len(EVALUATION_CASES) != 32:
    raise ValueError(
        f"Expected 32 evaluation cases, found {len(EVALUATION_CASES)}"
    )

def normalize(text: str) -> str:
    """Normalize text while preserving formatted currency values."""

    text = text.lower()

    # Remove commas used as currency thousands separators
    text = re.sub(r"(?<=\d),(?=\d)", "", text)

    # Preserve decimal points in numbers
    text = re.sub(r"[^a-z0-9.]+", " ", text)

    return text.strip()


def match_expected_term(term: str, answer: str, alternatives: dict):
    """
    Check whether an expected term or one of its
    explicitly approved alternatives appears in the answer.
    """

    normalized_term = normalize(term)

    if normalized_term in answer:
        return True, ""

    for alternative in alternatives.get(term, []):
        normalized_alternative = normalize(alternative)

        if normalized_alternative in answer:
            return True, alternative

    return False, ""


async def run_evaluation():

    results = []

    print("\n" + "=" * 70)
    print("       ENTERPRISE AI ASSISTANT - ROBUSTNESS EVALUATION")
    print("=" * 70)

    for case in EVALUATION_CASES:

        test_id = case["id"]
        question = case["question"]
        expected_category = case["category"]

        expected_terms = case.get("expected", [])
        forbidden_terms = case.get("forbidden", [])

        print(f"\nRunning {test_id}: {question}")

        start_time = time.perf_counter()

        try:
            # Step 1: Check intent classification
            predicted_category = classify_question(question)

            # Step 2: Run the assistant
            answer = await answer_question(
                question,
                category=predicted_category
            )

            elapsed = time.perf_counter() - start_time

            normalized_answer = normalize(answer)

            # Step 3: Check expected facts with approved alternatives
            expected_alternatives = case.get("expected_alternatives", {})

            missing_terms = []
            matched_alternatives = []

            for term in expected_terms:

                matched, alternative = match_expected_term(
                    term,
                    normalized_answer,
                    expected_alternatives
                )

                if not matched:
                    missing_terms.append(term)

                elif alternative:
                    matched_alternatives.append(
                        f"{term} -> {alternative}"
                    )

            # Step 4: Check forbidden facts
            detected_forbidden = [
                term for term in forbidden_terms
                if normalize(term) in normalized_answer
            ]

            # Step 5: Check classification
            classification_pass = (
                predicted_category == expected_category
            )

            # Step 6: Check answer quality
            answer_pass = (
                len(missing_terms) == 0
                and len(detected_forbidden) == 0
            )

            passed = classification_pass and answer_pass

            status = "PASS" if passed else "FAIL"

            print(f"Expected category : {expected_category}")
            print(f"Predicted category: {predicted_category}")
            print(f"Classification    : {'PASS' if classification_pass else 'FAIL'}")
            print(f"Answer validation : {'PASS' if answer_pass else 'FAIL'}")
            print(f"Time              : {elapsed:.2f} seconds")

            if missing_terms:
                print(f"Missing terms     : {missing_terms}")
            if matched_alternatives:
                print(f"Accepted alternatives: {matched_alternatives}")
            if detected_forbidden:
                print(f"Forbidden terms   : {detected_forbidden}")

            results.append({
                "test_id": test_id,
                "question": question,
                "expected_category": expected_category,
                "predicted_category": predicted_category,
                "classification_pass": classification_pass,
                "answer_pass": answer_pass,
                "status": status,
                "missing_terms": ", ".join(missing_terms),
                "forbidden_terms": ", ".join(detected_forbidden),
                "response_time_seconds": round(elapsed, 2),
                "matched_alternatives": ", ".join(matched_alternatives),
                "answer": answer
            })

        except Exception as error:

            elapsed = time.perf_counter() - start_time

            print(f"ERROR: {error}")

            results.append({
                "test_id": test_id,
                "question": question,
                "expected_category": expected_category,
                "predicted_category": "ERROR",
                "classification_pass": False,
                "answer_pass": False,
                "status": "ERROR",
                "missing_terms": "",
                "forbidden_terms": "",
                "response_time_seconds": round(elapsed, 2),
                "answer": str(error)
            })

    # --------------------------------------------------
    # FINAL REPORT
    # --------------------------------------------------

    total = len(results)

    passed = sum(
        result["status"] == "PASS"
        for result in results
    )

    failed = sum(
        result["status"] == "FAIL"
        for result in results
    )

    errors = sum(
        result["status"] == "ERROR"
        for result in results
    )

    accuracy = (passed / total * 100) if total else 0

    average_time = (
        sum(result["response_time_seconds"] for result in results)
        / total
    ) if total else 0

    print("\n" + "=" * 70)
    print("                    EVALUATION SUMMARY")
    print("=" * 70)

    print(f"Total tests       : {total}")
    print(f"Passed            : {passed}")
    print(f"Failed            : {failed}")
    print(f"Errors            : {errors}")
    print(f"Pass rate         : {accuracy:.2f}%")
    print(f"Average response  : {average_time:.2f} seconds")

    print("\nIndividual Results:")
    print("-" * 70)

    for result in results:
        print(
            f"{result['test_id']:10} "
            f"{result['status']:8} "
            f"{result['response_time_seconds']:>7.2f}s"
        )

    # --------------------------------------------------
    # SAVE CSV REPORT
    # --------------------------------------------------

    output_file = PROJECT_ROOT / "tests" / "evaluation_results.csv"

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\nDetailed report saved to:")
    print(output_file)

    print("\nEvaluation completed.")


if __name__ == "__main__":
    asyncio.run(run_evaluation())
