import os
import pandas as pd

from src.triage import triage_ticket
from src.utils import triage_result_to_dict


INPUT_FILE = "data/sample/evaluation_tickets.csv"
OUTPUT_FILE = "outputs/evaluation_results.csv"
CATEGORY_CONFUSION_FILE = "outputs/category_confusion_matrix.csv"
PRIORITY_CONFUSION_FILE = "outputs/priority_confusion_matrix.csv"
ROUTE_CONFUSION_FILE = "outputs/route_confusion_matrix.csv"
SENTIMENT_CONFUSION_FILE = "outputs/sentiment_confusion_matrix.csv"


def normalize(value):
    """
    Normalize text values before comparing expected vs predicted labels.
    """
    return str(value).strip().lower()


def is_match(expected, predicted):
    """
    Return True if expected and predicted values match after normalization.
    """
    return normalize(expected) == normalize(predicted)


def ensure_outputs_folder():
    """
    Create outputs folder if it does not exist.
    """
    os.makedirs("outputs", exist_ok=True)


def get_optional_expected_value(row, column_name):
    """
    Safely get an expected value from a row.
    Returns None if the column does not exist.
    """
    if column_name in row.index:
        return row[column_name]

    return None


def main():
    ensure_outputs_folder()

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"Could not find {INPUT_FILE}. "
            "Create this file first with labeled evaluation tickets."
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "ticket_id",
        "ticket_text",
        "expected_category",
        "expected_priority",
        "expected_route_to",
        "expected_sentiment",
    ]

    missing_columns = [
        column for column in required_columns if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns in {INPUT_FILE}: {missing_columns}"
        )

    results = []

    for _, row in df.iterrows():
        ticket_id = row["ticket_id"]
        ticket_text = str(row["ticket_text"])

        print(f"Evaluating ticket ID: {ticket_id}")

        result = triage_ticket(ticket_text)

        result_dict = triage_result_to_dict(ticket_text, result)

        result_dict["ticket_id"] = ticket_id

        result_dict["expected_category"] = row["expected_category"]
        result_dict["expected_priority"] = row["expected_priority"]
        result_dict["expected_route_to"] = row["expected_route_to"]
        result_dict["expected_sentiment"] = row["expected_sentiment"]

        result_dict["category_correct"] = is_match(
            row["expected_category"],
            result.category,
        )

        result_dict["priority_correct"] = is_match(
            row["expected_priority"],
            result.priority,
        )

        result_dict["route_correct"] = is_match(
            row["expected_route_to"],
            result.route_to,
        )

        result_dict["sentiment_correct"] = is_match(
            row["expected_sentiment"],
            result.sentiment,
        )

        expected_human_review = get_optional_expected_value(
            row,
            "expected_requires_human_review",
        )

        if expected_human_review is not None:
            result_dict["expected_requires_human_review"] = expected_human_review

            result_dict["human_review_correct"] = is_match(
                expected_human_review,
                result.requires_human_review,
            )

        results.append(result_dict)

    results_df = pd.DataFrame(results)

    category_accuracy = results_df["category_correct"].mean()
    priority_accuracy = results_df["priority_correct"].mean()
    route_accuracy = results_df["route_correct"].mean()
    sentiment_accuracy = results_df["sentiment_correct"].mean()

    print("\nEvaluation Results")
    print("------------------")
    print(f"Total tickets evaluated: {len(results_df)}")
    print(f"Category Accuracy:       {category_accuracy:.2%}")
    print(f"Priority Accuracy:       {priority_accuracy:.2%}")
    print(f"Route Accuracy:          {route_accuracy:.2%}")
    print(f"Sentiment Accuracy:      {sentiment_accuracy:.2%}")

    if "human_review_correct" in results_df.columns:
        human_review_accuracy = results_df["human_review_correct"].mean()
        print(f"Human Review Accuracy:   {human_review_accuracy:.2%}")

    results_df.to_csv(OUTPUT_FILE, index=False)

    print(f"\nSaved detailed evaluation results to: {OUTPUT_FILE}")

    category_confusion = pd.crosstab(
        results_df["expected_category"],
        results_df["category"],
        rownames=["Expected Category"],
        colnames=["Predicted Category"],
    )

    priority_confusion = pd.crosstab(
        results_df["expected_priority"],
        results_df["priority"],
        rownames=["Expected Priority"],
        colnames=["Predicted Priority"],
    )

    route_confusion = pd.crosstab(
        results_df["expected_route_to"],
        results_df["route_to"],
        rownames=["Expected Route"],
        colnames=["Predicted Route"],
    )

    sentiment_confusion = pd.crosstab(
        results_df["expected_sentiment"],
        results_df["sentiment"],
        rownames=["Expected Sentiment"],
        colnames=["Predicted Sentiment"],
    )

    category_confusion.to_csv(CATEGORY_CONFUSION_FILE)
    priority_confusion.to_csv(PRIORITY_CONFUSION_FILE)
    route_confusion.to_csv(ROUTE_CONFUSION_FILE)
    sentiment_confusion.to_csv(SENTIMENT_CONFUSION_FILE)

    print("\nSaved confusion matrices:")
    print(f"- {CATEGORY_CONFUSION_FILE}")
    print(f"- {PRIORITY_CONFUSION_FILE}")
    print(f"- {ROUTE_CONFUSION_FILE}")
    print(f"- {SENTIMENT_CONFUSION_FILE}")

    print("\nCategory Confusion Matrix")
    print("-------------------------")
    print(category_confusion)

    print("\nPriority Confusion Matrix")
    print("-------------------------")
    print(priority_confusion)

    print("\nRoute Confusion Matrix")
    print("----------------------")
    print(route_confusion)

    print("\nSentiment Confusion Matrix")
    print("--------------------------")
    print(sentiment_confusion)

    incorrect_results = results_df[
        ~(
            results_df["category_correct"]
            & results_df["priority_correct"]
            & results_df["route_correct"]
            & results_df["sentiment_correct"]
        )
    ]

    if len(incorrect_results) > 0:
        print("\nIncorrect or Partially Incorrect Predictions")
        print("--------------------------------------------")

        display_columns = [
            "ticket_id",
            "original_ticket",
            "expected_category",
            "category",
            "expected_priority",
            "priority",
            "expected_route_to",
            "route_to",
            "expected_sentiment",
            "sentiment",
        ]

        print(incorrect_results[display_columns].to_string(index=False))
    else:
        print("\nAll predictions matched the expected labels.")


if __name__ == "__main__":
    main()