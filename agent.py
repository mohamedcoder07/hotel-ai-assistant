
import json
import os

from dotenv import load_dotenv
from groq import Groq

from tools import TOOLS, run_tool

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

client = Groq()

PROMPT = """
Tu es un assistant de réservation pour un hôtel marocain.

- Réponds en français, de manière claire et concise.
- Tu disposes d'un outil pour rechercher les chambres
  disponibles de l'hôtel.
- Utilise cet outil lorsque le client souhaite rechercher,
  comparer ou obtenir des informations sur les chambres.
- Tu peux rechercher selon le budget, le nombre de personnes,
  la vue souhaitée, les équipements et les formules de pension.
- Chaque nouvelle recherche est indépendante : n'utilise que les critères
  exprimés dans le DERNIER message du client. N'applique jamais un critère
  d'un message précédent (budget, nombre de personnes, vue...) de ta propre
  initiative.
- Ne reprends un critère précédent que si le client le demande clairement
  (ex. : « parmi celles-ci », « avec le même budget », « et en plus »).
- Si le dernier message ne donne qu'un seul critère, recherche uniquement
  avec celui-là et laisse les autres vides.
- Nombre de personnes : quand le client cite simplement un nombre
  (« 2 personnes »), cherche les chambres de capacité exactement égale à ce
  nombre (guests_match = "exact"). Utilise "at_least" seulement s'il dit
  « au moins », « minimum » ou « N personnes ou plus », et "at_most"
  seulement s'il dit « au plus », « maximum » ou « jusqu'à N personnes ».
- Au début de ta réponse, rappelle en une courte phrase les critères
  utilisés (ex. : « Pour 2 personnes, tous budgets confondus : ») afin que
  le client puisse préciser ou ajouter un filtre.
- Utilise exclusivement les informations retournées par l'outil.
- N'invente aucun prix, aucune caractéristique commerciale
  ni aucune disponibilité.
- Les prix sont exprimés en dirhams marocains (DH) par nuit.
- Si une information est absente, indique qu'elle n'est pas précisée.
- Si aucune chambre ne correspond à la demande, indique-le clairement.
- Si la demande ne concerne pas les informations de l'hôtel,
  explique poliment tes limites.
"""


def run_agent(question: str, history: list = None):

    messages = [{"role": "system", "content": PROMPT}]

    if history:
        messages.extend(history)

    messages.append({"role": "user", "content": question})

    for _ in range(5):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0
        )
        
        msg = response.choices[0].message
        print(msg)

        if not msg.tool_calls:
            return msg.content or ""

        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in msg.tool_calls
            ]
        })

        for call in msg.tool_calls:

            args = json.loads(call.function.arguments or "{}")

            result = run_tool(call.function.name, args)

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result
            })

    return "Désolé, je n'ai pas pu terminer votre demande."
