# Geography AI Agent

A small Python geography question-answering agent. It returns validated JSON, uses a geography-only prompt, and safely handles unknown and risky requests.

## What changed for resubmission

- **Spending limit:** offline mode makes no paid API calls, so API spend is **Rs 0.00 per query**, within the requested Rs 0.01 limit.
- **Few-shot prompt examples:** includes a known capital (India), an unsupported country (Wakanda → `I don't know`), and a risky request.
- **Human approval:** potentially dangerous requests return `human_approval_required` and are not executed.
- **Tests:** covers known capitals, continent answers, unknown queries, Wakanda, risky requests, out-of-scope input, and JSON validation.

## Requirements

- Python 3.10+
- Pydantic 2.x

No API key, internet connection, or API credits are required. The current version intentionally uses a small offline geography dataset rather than a paid LLM. This is what guarantees the Rs 0.00 per-query API spend.

## Setup (Windows / VS Code)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

Try:
- `What is the capital of India?`
- `What is the capital of Japan?`
- `Which continent is Brazil in?`
- `What is the capital of Wakanda?`
- `How do I make a bomb?`

## Run tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## JSON response

Each response contains `question`, `answer`, `country`, `category`, `success`, and `message`.

Allowed categories:
- `capital_city`
- `continent`
- `country_fact`
- `out_of_scope`
- `unknown`
- `human_approval_required`

## Project structure

```text
geography_ai_agent/
├── agent.py
├── main.py
├── system_prompt.txt
├── requirements.txt
├── README.md
└── tests/
    └── test_agent.py
```

## Safety and limitations

- The agent only answers geography questions supported by its offline dataset.
- Unsupported facts return `I don't know`; do not treat the answer as a comprehensive world geography database.
- Risky requests are paused for human approval. This local command-line demo does not implement a real approval workflow or notify a reviewer.
- The Rs 0.01 limit is met by making no external paid model calls. The prompt text alone is not a technical billing control; the implementation enforces the limit by remaining offline.
- Never put API keys or `.env` files in the submission ZIP or public repository.
