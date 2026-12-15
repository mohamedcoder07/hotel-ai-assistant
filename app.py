import streamlit as st

# Configuration de la page (une seule fois, pour toute l'application)
st.set_page_config(
    page_title="Ocean View Resort - Agadir",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Pour l'instant, une seule page : l'assistant client (la page est dans le dossier vues/)
page = st.Page("vues/client.py")

st.navigation([page], position="hidden").run()
