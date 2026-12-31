"""Course step 10: collect one questionnaire response with input()."""

import csv
import sys

if sys.platform == 'win32':
    import os

    os.system('chcp 65001 > nul')
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
import json
import numpy as np
from pathlib import Path
from questionnaire import Questionnaire
from scoring import parse_answer

try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
QUESTIONNAIRE_PATH = DATA_DIR / "questionnaire.json"


def validate_questionnaire(definition):
    """Check that the questionnaire JSON has the fields this program needs."""
    required_fields = [
        "title", "min_answer", "max_answer", "response_options", "items", "subscales"
    ]
    for field_name in required_fields:
        if field_name not in definition:
            raise ValueError(f"Questionnaire definition is missing: {field_name}")

    if not isinstance(definition["title"], str) or definition["title"] == "":
        raise ValueError("Questionnaire title must be a non-empty string.")
    if not isinstance(definition["min_answer"], int):
        raise ValueError("min_answer must be an integer.")
    if not isinstance(definition["max_answer"], int):
        raise ValueError("max_answer must be an integer.")
    if definition["min_answer"] > definition["max_answer"]:
        raise ValueError("min_answer cannot be greater than max_answer.")
    expected_option_count = definition["max_answer"] - definition["min_answer"] + 1
    if not isinstance(definition["response_options"], list):
        raise ValueError("response_options must be a list.")
    if len(definition["response_options"]) != expected_option_count:
        raise ValueError("response_options must have one label for each answer value.")
    if not isinstance(definition["items"], list) or len(definition["items"]) == 0:
        raise ValueError("items must be a non-empty list.")
    if not isinstance(definition["subscales"], dict) or len(definition["subscales"]) == 0:
        raise ValueError("subscales must be a non-empty dictionary.")

    for item in definition["items"]:
        if (
            not isinstance(item, dict)
            or "id" not in item
            or "text" not in item
            or "subscale" not in item
        ):
            raise ValueError("Each item must have an id, text, and subscale.")
        if item["subscale"] not in definition["subscales"]:
            raise ValueError(f"Unknown subscale for item {item['id']}.")
        if "reverse_scored" in item and not isinstance(item["reverse_scored"], bool):
            raise ValueError(f"reverse_scored must be true or false for item {item['id']}.")


def load_questionnaire(questionnaire_path):
    """Load and validate a questionnaire JSON file."""
    try:
        with questionnaire_path.open(encoding="utf-8") as questionnaire_file:
            definition = json.load(questionnaire_file)
    except FileNotFoundError as error:
        raise ValueError(f"Questionnaire file was not found: {questionnaire_path}") from error
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Questionnaire JSON is malformed at line {error.lineno}, column {error.colno}."
        ) from error

    validate_questionnaire(definition)
    return definition


try:
    QUESTIONNAIRE_DATA = load_questionnaire(QUESTIONNAIRE_PATH)
except ValueError as error:
    raise SystemExit(f"Questionnaire setup problem: {error}") from error

QUESTIONNAIRE = Questionnaire(QUESTIONNAIRE_DATA)
SUBSCALES = QUESTIONNAIRE.subscales
MIN_ANSWER = QUESTIONNAIRE.min_answer
MAX_ANSWER = QUESTIONNAIRE.max_answer


def read_one_answer(item_id, item_text):
    """Ask for one answer and return an integer, or None if conversion fails."""
    print(f"\n{item_text}")
    option_labels = []
    for option_number in range(MIN_ANSWER, MAX_ANSWER + 1):
        label = QUESTIONNAIRE.response_options[option_number - MIN_ANSWER]
        option_labels.append(f"{option_number}={label}")
    print(" | ".join(option_labels))
    answer_text = input(f"Answer for {item_id}: ").strip()
    if answer_text == "":
        raise ValueError("An answer cannot be blank. Enter an integer from 0 to 4.")

    return parse_answer(answer_text)


def save_score_report(answers, total_score, maximum_score, subscale_scores):
    """Write a plain-text summary of the practice scores."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    report_path = DATA_DIR / "score_report.txt"

    report_lines = [QUESTIONNAIRE.title, "گزارش امتیاز تمرینی", ""]
    for item_id in answers:
        report_lines.append(f"پاسخ {item_id}: {answers[item_id]}")
    report_lines.append(f"نمره‌ی کل: {total_score} از {maximum_score}")
    report_lines.append("نمره‌ی زیرمقیاس‌ها:")
    for subscale_name in subscale_scores:
        subscale_maximum = len(SUBSCALES[subscale_name]) * MAX_ANSWER
        report_lines.append(
            f"{subscale_name}: {subscale_scores[subscale_name]} از {subscale_maximum}"
        )

    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"Text report saved to: {report_path}")


def read_csv_responses(csv_path):
    """Read response rows from a CSV file as dictionaries."""
    try:
        with csv_path.open(mode="r", newline="", encoding="utf-8") as csv_file:
            response_reader = csv.DictReader(csv_file, strict=True)
            required_columns = ["respondent_id"]
            for item in QUESTIONNAIRE.items:
                required_columns.append(item["id"])

            if response_reader.fieldnames is None:
                raise ValueError("The CSV file is empty or has no header row.")
            for column_name in required_columns:
                if column_name not in response_reader.fieldnames:
                    raise ValueError(f"The CSV file is missing column: {column_name}")

            return list(response_reader)
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Response CSV file was not found: {csv_path}") from error
    except csv.Error as error:
        raise ValueError(
            f"The response CSV is malformed near line {response_reader.line_num}."
        ) from error


def score_csv_responses(csv_responses):
    """Calculate total and subscale scores for each CSV response row."""
    scored_rows = []
    for response_row in csv_responses:
        answers = {}
        for item in QUESTIONNAIRE.items:
            item_id = item["id"]
            answers[item_id] = int(response_row[item_id])

        scored_answers, total_score, subscale_scores = QUESTIONNAIRE.score_answers(answers)
        scored_row = {
            "respondent_id": response_row["respondent_id"],
            "total_score": total_score,
        }
        for subscale_name in SUBSCALES:
            scored_row[f"{subscale_name}_score"] = subscale_scores[subscale_name]
        scored_rows.append(scored_row)
    return scored_rows


def write_csv_scores(scored_rows, csv_path):
    """Write scored response rows to a CSV file."""
    fieldnames = ["respondent_id", "total_score"]
    for subscale_name in SUBSCALES:
        fieldnames.append(f"{subscale_name}_score")

    with csv_path.open(mode="w", newline="", encoding="utf-8") as csv_file:
        score_writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        score_writer.writeheader()
        score_writer.writerows(scored_rows)


def save_score_plot(scored_rows):
    """Save a bar chart of the synthetic respondents' total scores."""
    if plt is None:
        print("Matplotlib is missing. Install project dependencies to create the plot.")
        return
    if len(scored_rows) == 0:
        print("No CSV responses are available to plot.")
        return

    respondent_ids = [row["respondent_id"] for row in scored_rows]
    total_scores = [row["total_score"] for row in scored_rows]
    figure, axes = plt.subplots()
    axes.bar(respondent_ids, total_scores)
    axes.set_title("نمره‌ی کل هر شرکت‌کننده")
    axes.set_xlabel("شناسه‌ی شرکت‌کننده")
    axes.set_ylabel("نمره‌ی کل")
    axes.grid(axis="y", alpha=0.25)
    plot_path = DATA_DIR / "score_distribution.png"
    figure.savefig(plot_path, dpi=150, bbox_inches="tight")
    plt.close(figure)
    print(f"Score plot saved to: {plot_path}")


def main():
    print(f"Scoring questionnaire: {QUESTIONNAIRE}")
    answers = {}

    for item in QUESTIONNAIRE.items:
        item_id = item["id"]
        while True:
            try:
                answer_number = read_one_answer(item_id, item["text"])
                if answer_number is not None:
                    QUESTIONNAIRE.validate_answer(answer_number)
            except ValueError as error:
                print(error)
            else:
                if answer_number is None:
                    print("Please enter a whole number, such as 0, 1, 2, 3, or 4.")
                else:
                    break

        answers[item_id] = answer_number
        print(f"Valid answer for {item_id}: {answer_number}")

    scored_answers, total_score, subscale_scores = QUESTIONNAIRE.score_answers(answers)
    answer_array = np.array(
        [scored_answers[item["id"]] for item in QUESTIONNAIRE.items]
    )
    print(f"Scored answers as a NumPy array: {answer_array}")
    numpy_total = np.sum(answer_array)
    numpy_mean = np.mean(answer_array)
    print(f"NumPy sum: {numpy_total}")
    print(f"Mean answer score: {numpy_mean:.2f}")
    if numpy_total == total_score:
        print("NumPy and calculate_total agree.")
    else:
        print("Warning: NumPy and calculate_total returned different totals.")
    maximum_score = len(answers) * MAX_ANSWER
    print(f"Total score: {total_score} / {maximum_score}")

    print("Subscale scores:")
    for subscale_name in SUBSCALES:
        subscale_maximum = len(SUBSCALES[subscale_name]) * MAX_ANSWER
        print(f"{subscale_name}: {subscale_scores[subscale_name]} / {subscale_maximum}")

    save_score_report(answers, total_score, maximum_score, subscale_scores)

    csv_path = DATA_DIR / "responses.csv"
    try:
        csv_responses = read_csv_responses(csv_path)
    except (FileNotFoundError, ValueError) as error:
        print(f"Could not read response CSV: {error}")
        return
    print(f"Loaded {len(csv_responses)} response rows from CSV.")
    scored_rows = score_csv_responses(csv_responses)
    scores_path = DATA_DIR / "scores.csv"
    write_csv_scores(scored_rows, scores_path)
    print(f"CSV score report saved to: {scores_path}")
    save_score_plot(scored_rows)


if __name__ == "__main__":
    main()
