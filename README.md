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

## 🧠 Comment l'assistant interprète les demandes

| Le client dit | Résultat |
|---|---|
| « 2 personnes » | chambres de capacité **exactement** 2 |
| « au moins 2 personnes », « 2 personnes ou plus » | chambres de capacité 2 **et plus** |
| « 3 personnes au maximum », « jusqu'à 3 personnes » | chambres de capacité 3 **et moins** |
| « moins de 1 100 DH » | prix par nuit ≤ 1 100 DH |
| « vue sur la mer / piscine / jardin » | filtre sur la vue |

Chaque recherche est **indépendante** : un critère d'un message précédent (par exemple le budget) n'est repris que si le client le demande (« parmi celles-ci », « avec le même budget »). L'assistant rappelle en début de réponse les critères utilisés, pour que le client puisse les corriger.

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

## 🐳 Docker

```bash
docker build -t hotel-ai-assistant .
docker run -p 8501:8501 -e GROQ_API_KEY=votre_cle_ici hotel-ai-assistant
```

- La clé API n'est **jamais** copiée dans l'image : `.env` est exclu par `.dockerignore`, la clé est fournie au lancement.
- L'image tourne avec un utilisateur non-root et expose le port `8501`.
- Un `HEALTHCHECK` interroge `/_stcore/health`.

## ☁️ Déploiement sur AWS

Un seul conteneur suffit : l'interface et l'agent tournent dans le même processus, aucune API séparée n'est nécessaire.

1. Pousser l'image dans **Amazon ECR**.
2. La déployer sur un service de conteneurs (par exemple **ECS Fargate** derrière un **Application Load Balancer**).
3. Fournir `GROQ_API_KEY` comme **secret** (AWS Secrets Manager ou variable d'environnement du service).
4. Régler le port du conteneur sur `8501` et le *health check* de la cible sur `/_stcore/health`.

> Streamlit utilise des **WebSockets** : vérifiez que le service choisi les prend en charge (c'est le cas d'un ALB devant ECS ou EC2).

## 🔒 Sécurité

- Ne jamais committer le fichier `.env` (déjà listé dans `.gitignore`).
- En cas de fuite d'une clé, la révoquer et en générer une nouvelle depuis la console Groq.

## 📝 Remarques

- Les données (`data.json`) sont fictives et servent à la démonstration. Pour un vrai hôtel, remplacez-les par les chambres réelles ou branchez `search_rooms` sur une base de données.
- Les photos viennent d'[Unsplash](https://unsplash.com/) et sont illustratives : elles ne représentent pas l'hôtel fictif.
- Les prix sont en dirhams marocains (DH) par nuit.
