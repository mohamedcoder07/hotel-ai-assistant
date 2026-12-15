import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

# Dossier data/ (à la racine du projet) : data.json et reviews.json
DOSSIER_DATA = Path(__file__).parent.parent / "data"


def charger(nom_fichier):
    """Lit un fichier JSON du dossier data/."""
    with open(DOSSIER_DATA / nom_fichier, "r", encoding="utf-8") as f:
        return json.load(f)


st.title("📊 Espace manager")
st.write("Bonjour ! Bienvenue dans votre espace de gestion de l'hôtel Ocean View.")

onglet_hotel, onglet_avis = st.tabs(["🏨 Vue d'ensemble", "💬 Analyse des avis"])

# ---------------------------------------------------------------------------
# Onglet 1 : vue d'ensemble de l'hôtel (données de data.json)
# ---------------------------------------------------------------------------
with onglet_hotel:
    donnees_hotel = charger("data.json")
    hotel = donnees_hotel["hotel"]
    chambres = pd.DataFrame(donnees_hotel["rooms"])
    st.caption(f"{hotel['name']} - {hotel['city']}, {hotel['country']}")

    # Quelques chiffres clés
    total_dispo = int(chambres["available_rooms"].sum())
    capacite = int((chambres["available_rooms"] * chambres["max_guests"]).sum())
    prix_moyen = (chambres["price_per_night_dh"] * chambres["available_rooms"]).sum() / total_dispo

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Catégories de chambres", len(chambres))
    col2.metric("Chambres disponibles", total_dispo)
    col3.metric("Capacité d'accueil", f"{capacite} pers.")
    col4.metric("Prix moyen par nuit", f"{prix_moyen:.0f} DH")

    # Graphique : chambres disponibles par catégorie
    st.subheader("Chambres disponibles par catégorie")
    graphique = chambres.rename(columns={"name": "Catégorie", "available_rooms": "Chambres disponibles"})
    st.altair_chart(
        alt.Chart(graphique).mark_bar(color="#ff7900").encode(
            y=alt.Y("Catégorie:N", sort="-x", axis=alt.Axis(title=None, labelLimit=300)),  # noms complets, horizontaux
            x=alt.X("Chambres disponibles:Q", axis=alt.Axis(tickMinStep=1)),
        )
    )

    # Tableau détaillé
    st.subheader("Détail des catégories")
    tableau = chambres[["name", "room_type", "price_per_night_dh", "available_rooms", "max_guests", "area_m2", "view"]]
    tableau = tableau.rename(columns={
        "name": "Catégorie",
        "room_type": "Type",
        "price_per_night_dh": "Prix / nuit (DH)",
        "available_rooms": "Disponibles",
        "max_guests": "Personnes max",
        "area_m2": "Surface (m²)",
        "view": "Vue",
    })
    st.dataframe(tableau, hide_index=True)

# ---------------------------------------------------------------------------
# Onglet 2 : avis clients
# ---------------------------------------------------------------------------
with onglet_avis:
    avis = charger("reviews.json")["reviews"]
    st.subheader("Analyse des avis clients")
    st.caption(f"{len(avis)} avis chargés (fichier reviews.json)")

    # Liste des avis
    for a in avis:
        st.write(f"**{a['date']}** : {a['text']}")

    # L'analyse des avis arrive à l'étape suivante
    st.info("Bientôt : l'analyse des avis.")
