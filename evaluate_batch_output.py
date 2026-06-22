import os
import pandas as pd


BATCH_OUTPUT_FILE = "outputs/batch_triage_results_20260611_002334.csv"
EVALUATED_OUTPUT_FILE = "outputs/batch_evaluation_results_20260611_002334.csv"


def normalize(value):
    return str(value).strip().lower()


def is_match(expected, predicted):
    return normalize(expected) == normalize(predicted)


def main():
    if not os.path.exists(BATCH_OUTPUT_FILE):
        raise FileNotFoundError(
            f"Could not find {BATCH_OUTPUT_FILE}. Update BATCH_OUTPUT_FILE with your actual batch results filename."
        )

    df = pd.read_csv(BATCH_OUTPUT_FILE)

    required_columns = [
        "expected_category",
        "expected_priority",
        "expected_route_to",
        "expected_sentiment",
        "category",
        "priority",
        "route_to",
        "sentiment",
    ]

    missing_columns = [column for column in required_columns if column not in df.columns]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}\n"
            "Add expected labels to your batch output CSV before evaluating."
        )

    df["category_correct"] = df.apply(
        lambda row: is_match(row["expected_category"], row["category"]),
        axis=1,
    )

    df["priority_correct"] = df.apply(
        lambda row: is_match(row["expected_priority"], row["priority"]),
        axis=1,
    )

    df["route_correct"] = df.apply(
        lambda row: is_match(row["expected_route_to"], row["route_to"]),
        axis=1,
    )

    df["sentiment_correct"] = df.apply(
        lambda row: is_match(row["expected_sentiment"], row["sentiment"]),
        axis=1,
    )

    print("\nBatch Evaluation Results")
    print("------------------------")
    print(f"Total tickets evaluated: {len(df)}")
    print(f"Category Accuracy:       {df['category_correct'].mean():.2%}")
    print(f"Priority Accuracy:       {df['priority_correct'].mean():.2%}")
    print(f"Route Accuracy:          {df['route_correct'].mean():.2%}")
    print(f"Sentiment Accuracy:      {df['sentiment_correct'].mean():.2%}")

    os.makedirs("outputs", exist_ok=True)
    df.to_csv(EVALUATED_OUTPUT_FILE, index=False)

    print(f"\nSaved evaluated batch results to: {EVALUATED_OUTPUT_FILE}")


if __name__ == "__main__":
    main()