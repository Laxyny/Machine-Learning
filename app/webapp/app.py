"""Jour 4 • Interface Streamlit. Depuis app/ : streamlit run webapp/app.py."""
from __future__ import annotations

import os
from urllib.parse import urlsplit

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 10
MOIS = {
    "Jan": "Janvier", "Feb": "Février", "Mar": "Mars", "Apr": "Avril",
    "May": "Mai", "June": "Juin", "Jul": "Juillet", "Aug": "Août",
    "Sep": "Septembre", "Oct": "Octobre", "Nov": "Novembre", "Dec": "Décembre",
}
VISITEURS = {
    "Returning_Visitor": "Visiteur de retour",
    "New_Visitor": "Nouveau visiteur",
    "Other": "Autre",
}

st.set_page_config(page_title="Probabilité d’achat", layout="wide")
st.html("""
<style>
    .stMainBlockContainer {max-width: 1160px; padding: 4rem clamp(1rem, 4vw, 3rem) 2rem;}
    .stMainBlockContainer h1 {font-size: 1.85rem; font-weight: 600; padding: 0;}
    .stMainBlockContainer [data-testid="stCaptionContainer"] p {color: #58625d;}
    .stMainBlockContainer h3 {font-size: 1.1rem; font-weight: 600; padding: 0 0 .5rem;}
    [data-testid="stForm"] {border-block: 1px solid #d5d9d6; padding-block: 1.5rem;}
    [data-testid="stFormSubmitButton"] {margin-top: .5rem;}
    [data-testid="stForm"] [data-testid="stColumn"]:has(h3) {min-width: min(100%, 275px);}
    [data-testid="stFormSubmitButton"] button {padding-inline: 1.4rem;}
    [data-testid="stMetricValue"] {font-size: clamp(1.25rem, 2vw, 1.6rem);}
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
        background: transparent; padding: 0; color: #555e59;
    }
    [data-testid="stAlertContentInfo"] p {font-size: .9rem;}
    @media (max-width: 1080px) {
        [data-testid="stHorizontalBlock"]:has(h3) {column-gap: 2rem;}
    }
</style>
""")


# 4.4.c — Un échec HTTP ne doit pas interrompre la saisie.
def appeler_api(methode: str, chemin: str, donnees: dict | None = None) -> dict | None:
    try:
        reponse = requests.request(methode, f"{API_URL}{chemin}", json=donnees, timeout=TIMEOUT)
    except requests.exceptions.RequestException:
        try:
            port = urlsplit(API_URL).port or 8000
        except ValueError:
            st.error("Adresse de l’API incorrecte. Vérifiez la variable API_URL.")
            return None
        st.error(
            f"API injoignable à l’adresse `{API_URL}`. Depuis le dossier `app/`, lancez "
            f"`python -m uvicorn api.main:app --port {port}`, puis réessayez."
        )
        return None

    try:
        contenu = reponse.json()
    except ValueError:
        st.error(f"Réponse illisible de l’API (HTTP {reponse.status_code}).")
        return None
    if not isinstance(contenu, dict):
        st.error("Format de réponse inattendu. Vérifiez l’adresse de l’API.")
        return None

    detail = contenu.get("detail", "Aucun détail fourni.")
    if reponse.status_code == 422 and isinstance(detail, list):
        st.error("Certaines valeurs ont été refusées par l’API (422).")
        for erreur in detail:
            if not isinstance(erreur, dict):
                st.error(str(erreur))
                continue
            champ = ".".join(str(c) for c in erreur.get("loc", []) if c != "body")
            st.error(f"**{champ or 'Requête'}** — {erreur.get('msg', 'Valeur incorrecte')}")
        return None
    if reponse.status_code >= 400:
        st.error(f"Erreur API {reponse.status_code} — {detail}")
        return None
    return contenu


def pourcentage(valeur: float) -> str:
    return f"{100 * valeur:.2f}".replace(".", ",") + " %"


def afficher_prediction(resultat: dict) -> None:
    """4.4.b — Le seuil et la décision sont fournis par le serveur."""
    proba = resultat.get("purchase_probability")
    seuil = resultat.get("decision_threshold")
    decision = resultat.get("predicted_purchase")
    if (not all(type(v) in (float, int) and 0 <= v <= 1 for v in (proba, seuil))
            or not isinstance(decision, bool)):
        st.error("La réponse de prédiction est incomplète ou invalide.")
        return

    p, d, s = st.columns(3, gap="large")
    p.metric("Probabilité d’achat", pourcentage(proba))
    p.progress(float(proba))
    d.metric("Décision", "Achat prédit" if decision else "Pas d’achat prédit")
    s.metric("Seuil de décision", pourcentage(seuil))
    st.caption(f"Dernière prédiction · Modèle v{resultat.get('model_version', 'inconnue')}")
    for message in resultat.get("warnings") or []:
        st.warning(message)


# 4.4.a — Les valeurs initiales reproduisent l’exemple de POST /predict.
EXEMPLE = {
    "ProductRelated": 25, "ProductRelated_Duration": 900.0,
    "Administrative": 2, "Administrative_Duration": 45.0,
    "Informational": 0, "Informational_Duration": 0.0,
    "PageValues": 12.5, "BounceRates": 1.0, "ExitRates": 3.0, "SpecialDay": 0.0,  # taux en %
    "VisitorType": "Returning_Visitor", "Month": "Nov", "Weekend": False,
    "OperatingSystems": 2, "Browser": 2, "Region": 1, "TrafficType": 2,
}


def saisir_session() -> dict:
    for champ, valeur in EXEMPLE.items():
        st.session_state.setdefault(champ, valeur)
    donnees = {}
    navigation, comportement, profil = st.columns(3, gap="large")
    with navigation:
        st.subheader("Navigation", anchor=False)
        for champ, libelle in [
            ("ProductRelated", "Pages produits"),
            ("Administrative", "Pages administratives"),
            ("Informational", "Pages d’information"),
        ]:
            st.markdown(f"**{libelle}**")
            pages, temps = st.columns(2, wrap=False)
            donnees[champ] = pages.number_input("Pages vues", min_value=0, key=champ)
            cle = champ + "_Duration"
            donnees[cle] = temps.number_input("Durée (s)", min_value=0.0, step=1.0, key=cle)

    with comportement:
        st.subheader("Engagement", anchor=False)
        donnees["PageValues"] = st.number_input(
            "Valeur moyenne des pages", min_value=0.0, step=0.5, key="PageValues"
        )
        for champ, libelle in [
            ("BounceRates", "Taux de rebond"),
            ("ExitRates", "Taux de sortie"),
            ("SpecialDay", "Proximité d’une date spéciale"),
        ]:
            taux = st.slider(libelle, 0.0, 100.0, step=0.1, format="%.1f %%", key=champ)
            donnees[champ] = round(taux / 100, 3)

    with profil:
        st.subheader("Profil de la session", anchor=False)
        donnees["VisitorType"] = st.selectbox(
            "Type de visiteur", list(VISITEURS), format_func=VISITEURS.get, key="VisitorType"
        )
        donnees["Month"] = st.selectbox(
            "Mois", list(MOIS), format_func=MOIS.get, key="Month"
        )
        donnees["Weekend"] = st.checkbox("Visite le week-end", key="Weekend")
        gauche, droite = st.columns(2, wrap=False)
        donnees["OperatingSystems"] = gauche.number_input(
            "Code système", min_value=1, key="OperatingSystems"
        )
        donnees["Browser"] = droite.number_input("Code navigateur", min_value=1, key="Browser")
        donnees["Region"] = gauche.number_input("Code région", min_value=1, key="Region")
        donnees["TrafficType"] = droite.number_input("Code trafic", min_value=1, key="TrafficType")
    return donnees


def reinitialiser():
    st.session_state.update(EXEMPLE)


etat = appeler_api("GET", "/health")
with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    st.title("Probabilité d’achat", anchor=False, width="content")
    if etat and etat.get("model_loaded"):
        statut = f"API connectée · v{etat.get('model_version', 'inconnue')}"
    elif etat:
        statut = "Modèle indisponible"
    else:
        statut = "API indisponible"
    st.caption(statut, width="content")

with st.form("session", border=False):
    donnees = saisir_session()
    with st.container(horizontal=True):
        predire = st.form_submit_button("Prédire", type="primary")
        st.form_submit_button("Réinitialiser", on_click=reinitialiser)

if predire and etat is not None:
    resultat = appeler_api("POST", "/predict", donnees)
    if resultat is not None:
        afficher_prediction(resultat)

# 4.4.d — Ces limites restent visibles, même lorsque l’API est indisponible.
st.info("Cette estimation ne garantit pas un achat. Elle est moins fiable en janvier et en avril, "
        "deux mois absents des données d’entraînement.")
