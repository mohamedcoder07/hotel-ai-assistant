import json
from pathlib import Path

import boto3
import pandas as pd
import streamlit as st

# Client SageMaker. Sur l'EC2, boto3 utilise le rôle IAM de l'instance (aucune clé à écrire).
runtime = boto3.client("sagemaker-runtime", region_name="eu-west-3")


def analyser_avis(texte):
    """Envoie un avis au modèle SageMaker et renvoie 'Positif' ou 'Négatif'."""
    reponse = runtime.invoke_endpoint(
        EndpointName="hotel-sentiment",
        ContentType="application/json",
        # top_k=None : le modèle renvoie le score de chaque sentiment (positif, neutre, négatif)
        Body=json.dumps({"inputs": texte, "parameters": {"top_k": None}}),
    )
    resultat = json.loads(reponse["Body"].read())
    if isinstance(resultat[0], list):  # selon la version, la réponse peut être dans une liste de plus
        resultat = resultat[0]
    scores = {r["label"].lower(): r["score"] for r in resultat}

    # Pas de "neutre" : on compare simplement le score positif et le score négatif
    return "Positif" if scores.get("positive", 0) >= scores.get("negative", 0) else "Négatif"


st.title("📊 Espace manager")
st.write("Bonjour ! Cet espace vous permet d'analyser les avis clients de l'hôtel Ocean View.")

# 1) Charger les avis (fichier reviews.json)
chemin = Path(__file__).parent.parent / "data/reviews.json"
with open(chemin, "r", encoding="utf-8") as f:
    avis = json.load(f)["reviews"]

st.subheader(f"{len(avis)} avis clients")
st.dataframe(pd.DataFrame(avis), hide_index=True)

# 2) Envoyer chaque avis au modèle SageMaker
if st.button("Analyser les avis"):
    sentiments = []
    barre = st.progress(0)

    try:
        for i, a in enumerate(avis):
            sentiments.append(analyser_avis(a["text"]))
            barre.progress((i + 1) / len(avis))
    except Exception as e:
        print(f"Erreur SageMaker : {e}")  # visible dans les logs
        st.error("Le service d'analyse (SageMaker) est indisponible.")
        st.stop()

    # 3) Calculer les pourcentages
    df = pd.DataFrame(avis)
    df["Sentiment"] = sentiments
    pourcentages = df["Sentiment"].value_counts(normalize=True) * 100
    pourcentages = pourcentages.reindex(["Positif", "Négatif"]).fillna(0).round(1)

    # 4) Afficher le graphique en barres
    st.subheader("Répartition des avis (%)")
    st.bar_chart(pourcentages)

    col1, col2 = st.columns(2)
    col1.metric("Avis positifs", f"{pourcentages['Positif']} %")
    col2.metric("Avis négatifs", f"{pourcentages['Négatif']} %")

    st.subheader("Détail avis par avis")
    st.dataframe(df[["text", "Sentiment"]], hide_index=True)
