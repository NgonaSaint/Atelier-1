# agent.py
"""La classe Agent et la boucle ReAct (~ 40 lignes)."""

from ollama import chat
from tools import TOOLS, TOOLS_SCHEMA


class Agent:
    def __init__(self, model: str = "llama4", system_prompt: str = ""):
        self.model = model
        self.history = [{"role": "system", "content": system_prompt}]
        self.max_iterations = 10

    def run(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})

        for _ in range(self.max_iterations):
            response = chat(
                model=self.model,
                messages=self.history,
                tools=TOOLS_SCHEMA,
            )
            msg = response["message"]
            self.history.append(msg)

            # Cas 1 : pas d'outil demandé -> c'est la réponse finale
            if not msg.get("tool_calls"):
                return msg["content"]

            # Cas 2 : un ou plusieurs outils à appeler
            for call in msg["tool_calls"]:
                self._execute_tool(call)

        return "Nombre maximum d'itérations atteint sans réponse finale."

    def _execute_tool(self, call: dict):
        fn_name = call["function"]["name"]
        fn_args = call["function"]["arguments"]

        if fn_name not in TOOLS:
            result = f"Erreur : outil inconnu '{fn_name}'"
        else:
            try:
                result = TOOLS[fn_name](**fn_args)
            except Exception as e:
                # L'erreur devient une observation : l'agent peut réessayer
                result = f"Erreur lors de l'exécution : {e}"

        self.history.append({
            "role": "tool",
            "content": str(result),
            "tool_name": fn_name,
        })
