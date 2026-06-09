# main.py
"""Point d'entrée CLI."""

from agent import Agent
from prompts import SYSTEM_PROMPT


agent = Agent(model="llama3.1", system_prompt=SYSTEM_PROMPT)


def main():
    print("Agent local prêt. Tape 'exit' ou 'quit' pour sortir.")
    while True:
        user_input = input("\n> ")
        if user_input.lower() in {"exit", "quit"}:
            break
        response = agent.run(user_input)
        print(f"\n🤖 {response}")


if __name__ == "__main__":
    main()
