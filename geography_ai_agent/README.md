# Geography AI Agent

A beginner-friendly Python project that answers simple geography questions and returns a consistent structured JSON object.

## Features

- Geography-only system prompt
- Structured output using a Pydantic model
- JSON validation before returning a response
- Safe fallback responses for empty/long questions, missing API keys, and service errors
- Automated tests that do not require an API call

## Requirements

- Python 3.10 or newer
- An OpenAI API key with API access and billing configured
- Internet connection for live AI answers

> A ChatGPT subscription and API billing are separate. Do not share your API key or upload your `.env` file.

## Setup on Windows / VS Code

1. Extract the ZIP file.
2. Open the `geography_ai_agent` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt or run:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

6. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

7. Copy `.env.example` to `.env` and add your API key:

   ```text
   OPENAI_API_KEY=your_real_api_key
   OPENAI_MODEL=gpt-4o-mini
   ```

8. Run the agent:

   ```powershell
   python main.py
   ```

## Example questions

- What is the capital of India?
- What is the capital of Japan?
- Which continent is Brazil in?
- What is the capital of France?
- Tell me a joke. (Should be rejected as out of scope.)

## Run tests

```powershell
python -m unittest discover -s tests -v
```

The tests check the JSON structure and input handling without making paid API calls.

## JSON response structure

Every result uses these fields:

| Field | Meaning |
|---|---|
| `question` | Original user question |
| `answer` | Answer, or `null` when unavailable |
| `country` | Related country, or `null` |
| `category` | One of the allowed categories |
| `success` | Whether a reliable answer was produced |
| `message` | Short explanation |

## Project files

- `main.py` — command-line user interface
- `agent.py` — AI call, validation, and fallback handling
- `system_prompt.txt` — agent role and safety instructions
- `tests/test_agent.py` — automated tests
- `.env.example` — API key configuration template
- `examples/sample_output.json` — example JSON result

## Important safety note

The system prompt helps keep the agent focused, but it is not a guarantee that every geography fact is correct. Verify important facts independently. Never commit or submit your real `.env` file or API key.
