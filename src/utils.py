import os
from datetime import datetime

import pandas as pd

from src.schemas import CaseTriage


def ensure_outputs_folder() -> None:
    """
    Create outputs folder if it does not exist.
    """
    os.makedirs("outputs", exist_ok=True)


def triage_result_to_dict(ticket_text: str, result: CaseTriage) -> dict:
    """
    Convert a CaseTriage object into a flat dictionary.
    """
    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "original_ticket": ticket_text,
        "detected_language": result.detected_language,
        "translated_ticket": result.translated_ticket,
        "category": result.category,
        "priority": result.priority,
        "sentiment": result.sentiment,
        "summary": result.summary,
        "route_to": result.route_to,
        "requires_human_review": result.requires_human_review,
        "suggested_response": result.suggested_response
    }


def save_single_result(ticket_text: str, result: CaseTriage) -> str:
    """
    Save one triage result to outputs/triage_history.csv.
    """
    ensure_outputs_folder()

    output_path = "outputs/triage_history.csv"
    row = triage_result_to_dict(ticket_text, result)

    new_df = pd.DataFrame([row])

    if os.path.exists(output_path):
        old_df = pd.read_csv(output_path)
        final_df = pd.concat([old_df, new_df], ignore_index=True)
    else:
        final_df = new_df

    final_df.to_csv(output_path, index=False)

    return output_path


def save_batch_results(results: list[dict]) -> str:
    """
    Save batch triage results to a timestamped CSV file.
    """
    ensure_outputs_folder()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"outputs/batch_triage_results_{timestamp}.csv"

    df = pd.DataFrame(results)
    df.to_csv(output_path, index=False)

    return output_path


def find_ticket_column(df: pd.DataFrame) -> str | None:
    """
    Try to automatically find the ticket text column in a CSV.
    """
    possible_columns = [
        "ticket",
        "ticket_text",
        "description",
        "body",
        "message",
        "text",
        "customer_message",
        "issue",
        "subject"
    ]

    lower_columns = {col.lower(): col for col in df.columns}

    for possible in possible_columns:
        if possible in lower_columns:
            return lower_columns[possible]

    return None