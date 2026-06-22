from langchain_openai import ChatOpenAI

from src.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    OPENROUTER_MODEL,
    APP_SITE_URL,
    APP_SITE_NAME,
    TEMPERATURE,
    validate_config,
)
from src.schemas import CaseTriage
from src.routing_rules import apply_business_rules

def get_triage_model():
    """
    Create the GPT-4o mini model through OpenRouter.
    """
    validate_config()

    model = ChatOpenAI(
        model=OPENROUTER_MODEL,
        temperature=TEMPERATURE,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL,
        default_headers={
            "HTTP-Referer": APP_SITE_URL,
            "X-OpenRouter-Title": APP_SITE_NAME,
        },
    )

    return model.with_structured_output(CaseTriage)


def build_triage_prompt(ticket_text: str) -> str:
    """
    Build the prompt for the AI triage assistant.
    """
    return f"""
You are an AI customer support case triage assistant.

The customer ticket may be written in any language.

Your tasks:
1. Detect the language of the customer ticket.
2. Translate the ticket meaning into English.
3. Categorize the issue.
4. Assign priority.
5. Detect customer sentiment.
6. Summarize the issue in one sentence in English.
7. Route the ticket to the correct support team.
8. Decide whether human review is required.
9. Write a professional suggested response in the same language as the original customer ticket.

Available categories:
- Shipping
- Billing
- Refund
- Technical Issue
- Account Access
- Product Question
- Returns and Exchanges
- Complaint
- Other

Available priorities:
- Low
- Medium
- High
- Urgent

Available routes:
- Logistics Support
- Billing Support
- Technical Support
- Account Support
- Product Support
- Returns Team
- General Support
- Escalations Team

Priority rules:
- Use Low for general questions or non-urgent product questions.
- Use Medium for normal issues that need support.
- Use High when the customer is frustrated, blocked, charged incorrectly, or missing an order.
- Use Urgent for fraud, legal threats, chargebacks, severe anger, manager escalation, or safety/security concerns.

Routing rules:
- Shipping, delivery, package, tracking, or missing order -> Logistics Support.
- Billing, invoice, payment, subscription, duplicate charge, or refund -> Billing Support.
- Login, password, account lockout, or verification -> Account Support.
- App bugs, website errors, crashes, or technical failures -> Technical Support.
- Returns, exchanges, defective items, damaged products -> Returns Team.
- Legal, fraud, chargeback, manager escalation, or severe anger -> Escalations Team.

Response rules:
- Be empathetic and professional.
- Do not promise refunds, replacements, credits, or delivery dates unless the customer explicitly provided that information.
- Do not say the issue is already fixed.
- Keep the response concise.
- The suggested response must be in the same language as the original customer message.

Customer ticket:
{ticket_text}
"""


def triage_ticket(ticket_text: str) -> CaseTriage:
    """
    Triage a single customer ticket.
    """
    if not ticket_text or not ticket_text.strip():
        raise ValueError("Ticket text cannot be empty.")

    structured_model = get_triage_model()
    prompt = build_triage_prompt(ticket_text)

    result = structured_model.invoke(prompt)

    result = apply_business_rules(result, ticket_text)

    return result