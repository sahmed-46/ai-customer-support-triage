from src.schemas import CaseTriage
from src.routing_rules import apply_business_rules


def make_result():
    return CaseTriage(
        detected_language="en",
        translated_ticket="Test ticket",
        category="Other",
        priority="Medium",
        sentiment="Neutral",
        summary="Test summary",
        route_to="General Support",
        requires_human_review=False,
        suggested_response="Test response"
    )


def test_fraud_routes_to_escalations():
    result = make_result()
    ticket = "This is fraud and I want to speak to a manager."

    updated = apply_business_rules(result, ticket)

    assert updated.priority == "Urgent"
    assert updated.route_to == "Escalations Team"
    assert updated.requires_human_review is True


def test_billing_routes_to_billing_support():
    result = make_result()
    ticket = "I was charged twice for my subscription."

    updated = apply_business_rules(result, ticket)

    assert updated.category == "Billing"
    assert updated.route_to == "Billing Support"


def test_shipping_routes_to_logistics_support():
    result = make_result()
    ticket = "My package has not arrived yet."

    updated = apply_business_rules(result, ticket)

    assert updated.category == "Shipping"
    assert updated.route_to == "Logistics Support"


def test_account_routes_to_account_support():
    result = make_result()
    ticket = "I cannot log in to my account."

    updated = apply_business_rules(result, ticket)

    assert updated.category == "Account Access"
    assert updated.route_to == "Account Support"