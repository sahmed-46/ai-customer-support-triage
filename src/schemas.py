from pydantic import BaseModel, Field
from typing import Literal


class CaseTriage(BaseModel):
    detected_language: str = Field(
        description="Detected language code, for example en, es, fr, de, hi."
    )

    translated_ticket: str = Field(
        description="English translation of the customer ticket. If already English, repeat the original meaning in English."
    )

    category: Literal[
        "Shipping",
        "Billing",
        "Refund",
        "Technical Issue",
        "Account Access",
        "Product Question",
        "Returns and Exchanges",
        "Complaint",
        "Other"
    ]

    priority: Literal[
        "Low",
        "Medium",
        "High",
        "Urgent"
    ]

    sentiment: Literal[
        "Neutral",
        "Confused",
        "Frustrated",
        "Angry"
    ]

    summary: str = Field(
        description="One-sentence summary of the customer issue in English."
    )

    route_to: Literal[
        "Logistics Support",
        "Billing Support",
        "Technical Support",
        "Account Support",
        "Product Support",
        "Returns Team",
        "General Support",
        "Escalations Team"
    ]

    requires_human_review: bool = Field(
        description="True if the ticket should be reviewed by a human agent."
    )

    suggested_response: str = Field(
        description="Professional response draft in the same language as the customer ticket."
    )


class BatchTriageResult(BaseModel):
    ticket_id: str
    original_ticket: str
    triage: CaseTriage