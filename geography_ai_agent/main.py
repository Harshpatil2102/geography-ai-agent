"""Command-line entry point for the Geography AI Agent."""
import json
from agent import GeographyAgent

def main():
    print("=== Geography AI Agent ===")
    print("Ask a simple geography question, or type 'exit' to quit.\n")
    agent = GeographyAgent()

    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        result = agent.answer(question)
        # Print only JSON so the output is easy to test or reuse.
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print()

if __name__ == "__main__":
    main()
