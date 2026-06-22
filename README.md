# AI Customer Support Case Triage

This project is an AI-powered customer support case triage system.

It allows a user to paste a customer ticket or upload a CSV file. The AI then:

- Detects the ticket language
- Translates the ticket meaning into English
- Categorizes the issue
- Assigns priority
- Detects sentiment
- Summarizes the case
- Routes the ticket to the correct support team
- Suggests a professional customer response
- Flags cases that require human review

## Tech Stack

- Python
- Streamlit
- OpenAI
- LangChain
- Pydantic
- Pandas
- Langdetect

## Project Relevance

This project is inspired by enterprise customer support tools such as:

- Salesforce Service Cloud
- Einstein Case Classification
- Agentforce-style service automation

## Setup

Create a virtual environment:

```bash
python -m venv venv
```

## Evaluation

To evaluate the system, I created a labeled test set containing customer tickets with expected category, priority, route, and sentiment labels.

The AI predictions were compared against these expected labels.

Metrics used:

- Category accuracy
- Priority accuracy
- Routing accuracy
- Sentiment accuracy
- Human review flag accuracy

Suggested responses were manually reviewed using a 1–5 rubric based on relevance, empathy, safety, and professionalism.

## Sample Evaluation Results

| Metric | Accuracy |
|---|---:|
| Category Accuracy | 90% |
| Priority Accuracy | 80% |
| Route Accuracy | 90% |
| Sentiment Accuracy | 70% |