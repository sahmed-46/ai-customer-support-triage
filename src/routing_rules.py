from src.schemas import CaseTriage


URGENT_KEYWORDS = [
    "legal",
    "lawsuit",
    "sue",
    "fraud",
    "scam",
    "chargeback",
    "police",
    "attorney",
    "lawyer",
    "manager",
    "supervisor",
    "cancel immediately",
    "very angry",
    "unacceptable"
]

BILLING_KEYWORDS = [
    "charged",
    "charge",
    "billing",
    "invoice",
    "payment",
    "subscription",
    "refund",
    "duplicate charge",
    "credit card",
    "transaction"
]

SHIPPING_KEYWORDS = [
    "order",
    "delivery",
    "delivered",
    "shipping",
    "tracking",
    "package",
    "parcel",
    "shipment",
    "arrived",
    "missing order"
]

ACCOUNT_KEYWORDS = [
    "login",
    "log in",
    "password",
    "account",
    "reset",
    "sign in",
    "locked out",
    "verification"
]

TECHNICAL_KEYWORDS = [
    "bug",
    "error",
    "crash",
    "crashing",
    "not working",
    "broken",
    "app",
    "website",
    "server",
    "technical"
]

RETURN_KEYWORDS = [
    "return",
    "exchange",
    "replacement",
    "defective",
    "damaged item",
    "wrong item"
]


def contains_any(text: str, keywords: list[str]) -> bool:
    """
    Check whether text contains any keyword from a list.
    """
    text = text.lower()
    return any(keyword in text for keyword in keywords)


def apply_business_rules(result: CaseTriage, ticket_text: str) -> CaseTriage:
    """
    Apply deterministic business rules after AI triage.
    These rules override the AI when company policy requires it.
    """

    text = ticket_text.lower()

    if contains_any(text, URGENT_KEYWORDS):
        result.priority = "Urgent"
        result.route_to = "Escalations Team"
        result.requires_human_review = True
        return result

    if contains_any(text, BILLING_KEYWORDS):
        if result.category not in ["Refund", "Billing"]:
            result.category = "Billing"
        result.route_to = "Billing Support"

    elif contains_any(text, SHIPPING_KEYWORDS):
        result.category = "Shipping"
        result.route_to = "Logistics Support"

    elif contains_any(text, ACCOUNT_KEYWORDS):
        result.category = "Account Access"
        result.route_to = "Account Support"

    elif contains_any(text, TECHNICAL_KEYWORDS):
        result.category = "Technical Issue"
        result.route_to = "Technical Support"

    elif contains_any(text, RETURN_KEYWORDS):
        result.category = "Returns and Exchanges"
        result.route_to = "Returns Team"

    if result.priority == "Urgent":
        result.requires_human_review = True

    if result.sentiment == "Angry":
        result.requires_human_review = True

    return result