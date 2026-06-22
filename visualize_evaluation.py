import os

import matplotlib.pyplot as plt
import pandas as pd


EVALUATION_FILE = "outputs/evaluation_results.csv"
VISUALIZATION_FOLDER = "outputs/visualizations"


def ensure_visualization_folder():
    os.makedirs(VISUALIZATION_FOLDER, exist_ok=True)


def load_evaluation_results():
    if not os.path.exists(EVALUATION_FILE):
        raise FileNotFoundError(
            f"Could not find {EVALUATION_FILE}. "
            "Run `python evaluate.py` first."
        )

    return pd.read_csv(EVALUATION_FILE)


def save_accuracy_bar_chart(df):
    metrics = {
        "Category": df["category_correct"].mean(),
        "Priority": df["priority_correct"].mean(),
        "Route": df["route_correct"].mean(),
        "Sentiment": df["sentiment_correct"].mean(),
    }

    if "human_review_correct" in df.columns:
        metrics["Human Review"] = df["human_review_correct"].mean()

    labels = list(metrics.keys())
    values = [value * 100 for value in metrics.values()]

    plt.figure(figsize=(9, 5))
    plt.bar(labels, values)
    plt.ylim(0, 100)
    plt.ylabel("Accuracy (%)")
    plt.title("AI Triage Accuracy by Field")

    for index, value in enumerate(values):
        plt.text(index, value + 1, f"{value:.1f}%", ha="center")

    output_path = f"{VISUALIZATION_FOLDER}/accuracy_bar_chart.png"
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return output_path


def save_correct_vs_incorrect_chart(df):
    correct_counts = {
        "Category": int(df["category_correct"].sum()),
        "Priority": int(df["priority_correct"].sum()),
        "Route": int(df["route_correct"].sum()),
        "Sentiment": int(df["sentiment_correct"].sum()),
    }

    total = len(df)
    incorrect_counts = {
        key: total - value for key, value in correct_counts.items()
    }

    labels = list(correct_counts.keys())
    correct_values = list(correct_counts.values())
    incorrect_values = list(incorrect_counts.values())

    plt.figure(figsize=(9, 5))
    plt.bar(labels, correct_values, label="Correct")
    plt.bar(labels, incorrect_values, bottom=correct_values, label="Incorrect")

    plt.ylabel("Number of Tickets")
    plt.title("Correct vs Incorrect Predictions")
    plt.legend()

    output_path = f"{VISUALIZATION_FOLDER}/correct_vs_incorrect_chart.png"
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return output_path


def save_confusion_matrix(df, expected_column, predicted_column, title, filename):
    matrix = pd.crosstab(
        df[expected_column],
        df[predicted_column],
        rownames=["Actual"],
        colnames=["Predicted"]
    )

    plt.figure(figsize=(10, 6))
    plt.imshow(matrix, aspect="auto")

    plt.title(title)
    plt.xlabel("Predicted")
    plt.ylabel("Actual")

    plt.xticks(
        range(len(matrix.columns)),
        matrix.columns,
        rotation=45,
        ha="right"
    )

    plt.yticks(
        range(len(matrix.index)),
        matrix.index
    )

    for i in range(len(matrix.index)):
        for j in range(len(matrix.columns)):
            plt.text(
                j,
                i,
                matrix.iloc[i, j],
                ha="center",
                va="center"
            )

    output_path = f"{VISUALIZATION_FOLDER}/{filename}"
    plt.colorbar(label="Count")
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return output_path


def save_all_visualizations():
    ensure_visualization_folder()

    df = load_evaluation_results()

    generated_files = []

    generated_files.append(save_accuracy_bar_chart(df))
    generated_files.append(save_correct_vs_incorrect_chart(df))

    generated_files.append(
        save_confusion_matrix(
            df,
            expected_column="expected_category",
            predicted_column="category",
            title="Category: Actual vs Predicted",
            filename="category_confusion_matrix.png"
        )
    )

    generated_files.append(
        save_confusion_matrix(
            df,
            expected_column="expected_priority",
            predicted_column="priority",
            title="Priority: Actual vs Predicted",
            filename="priority_confusion_matrix.png"
        )
    )

    generated_files.append(
        save_confusion_matrix(
            df,
            expected_column="expected_route_to",
            predicted_column="route_to",
            title="Route: Actual vs Predicted",
            filename="route_confusion_matrix.png"
        )
    )

    generated_files.append(
        save_confusion_matrix(
            df,
            expected_column="expected_sentiment",
            predicted_column="sentiment",
            title="Sentiment: Actual vs Predicted",
            filename="sentiment_confusion_matrix.png"
        )
    )

    return generated_files


def main():
    generated_files = save_all_visualizations()

    print("Generated visualizations:")
    for file in generated_files:
        print(f"- {file}")


if __name__ == "__main__":
    main()