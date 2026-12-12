# 🏨 Hotel AI Assistant

Assistant IA de réservation pour un hôtel, présenté comme un **vrai site d'hôtel** : page d'accueil, chambres avec photos, et un chat intégré qui aide les clients à trouver la chambre idéale (budget, nombre de personnes, vue).

Le projet illustre comment un hôtel peut mettre un assistant IA à disposition de ses clients sur son site web. Les données de démonstration sont celles d'un hôtel fictif, l'**Ocean View Resort** à Agadir (Maroc).

![Aperçu de l'application](docs/screenshot.jpg)

## ✨ Fonctionnalités

- **Interface type site d'hôtel** : bandeau d'accueil, cartes des chambres, galerie, chat intégré (Streamlit + CSS).
- **Assistant conversationnel en français** propulsé par un modèle Groq, avec appel d'outil (*function calling*).
- **Recherche de chambres** par budget, nombre de personnes et vue.
- **Suggestions cliquables** pour guider les visiteurs qui ne savent pas quoi demander.
- **Réponses fiables** : l'assistant n'utilise que les données renvoyées par l'outil et n'invente ni prix ni disponibilité.
- **Prêt pour Docker / AWS** : un seul conteneur, clé API fournie à l'exécution.

## 🗂️ Structure du projet

| Fichier | Rôle |
|---|---|
| `app.py` | Interface Streamlit (page d'hôtel, chambres, chat) |
| `agent.py` | Agent : prompt, appel du modèle Groq, boucle d'outils |
| `tools.py` | Outil `search_rooms` et sa définition pour le modèle |
| `data.json` | Données de l'hôtel et des chambres |
| `Dockerfile` | Image Docker de l'application |
| `requirements.txt` | Dépendances Python |
| `notebook.ipynb` | Notebook d'expérimentation |

## 🚀 Lancer en local

Prérequis : Python 3.10+ et une clé API [Groq](https://console.groq.com/).

```bash
# 1. Créer l'environnement et installer les dépendances
python -m venv venv
venv\Scripts\activate        # Windows  (Linux/macOS : source venv/bin/activate)
pip install -r requirements.txt

# 2. Configurer la clé API : créer un fichier .env à la racine
echo GROQ_API_KEY=votre_cle_ici > .env

# 3. Lancer l'application
streamlit run app.py
```

L'application est disponible sur http://localhost:8501.

> Après une modification de `agent.py` ou `tools.py`, **redémarrez Streamlit** (`Ctrl+C` puis relancer) : les modules déjà importés restent en mémoire.

### Variables d'environnement

| Variable | Obligatoire | Description |
|---|---|---|
| `GROQ_API_KEY` | oui | Clé API Groq |
| `GROQ_MODEL` | non | Modèle utilisé (défaut : `openai/gpt-oss-120b`) |

## 📝 Remarque

Les données de l'hôtel (`data.json`) sont **fictives** et servent uniquement à la démonstration.
