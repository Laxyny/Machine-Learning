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

st.set_page_config(page_title="Probabilité d’achat", page_icon=":material/shopping_bag:", layout="wide")
st.html("""
<style>
    .stMainBlockContainer {max-width: 1240px; padding-top: 3.5rem; padding-bottom: 2rem;}
    .stMainBlockContainer h1 {letter-spacing: -0.035em; font-size: 2rem; padding: 0;}
    .stMainBlockContainer h3 {font-size: 1.16rem; padding: 0 0 .65rem; border-bottom: 1px solid #d9e1ef;}
    [data-testid="stForm"] > div {gap: 1.25rem;}
    [data-testid="stForm"] [data-testid="stColumn"]:has(h3) {
        min-width: min(100%, 310px); padding: 1.25rem; box-shadow: 0 3px 8px #18335806;
    }
    [data-testid="stForm"] [data-testid="stColumn"]:has(h3), [data-testid="stMetric"] {
        background: light-dark(white, #1d2739);
    }
    [data-testid="stMetricValue"] {font-size: clamp(1.3rem, 2.2vw, 2rem);}
    @media (max-width: 1220px) {
        .stMainBlockContainer {padding-inline: 1.25rem;}
        [data-testid="stForm"] [data-testid="stColumn"]:has(h3) {padding: 1rem; min-width: min(100%, 298px);}
    }
    [data-testid="stFormSubmitButton"] button {min-height: 2.85rem;}
    @media (max-width: 768px) {
        .stMainBlockContainer {padding: 3.5rem 1rem 1rem;}
        .stMainBlockContainer h1 {font-size: 1.65rem;}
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

    st.markdown("**Dernière prédiction**")
    p, d, s = st.columns(3)
    p.metric("Probabilité d’achat", pourcentage(proba), border=True)
    d.metric("Décision", "Achat prédit" if decision else "Pas d’achat prédit", border=True)
    s.metric("Seuil de décision", pourcentage(seuil), border=True)
    st.progress(float(proba))
    st.caption(f"Modèle v{resultat.get('model_version', 'inconnue')} · "
               "Relancez la prédiction après toute modification des champs.")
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
    navigation, comportement, profil = st.columns(3, gap="medium", border=True)
    with navigation:
        st.subheader(":primary[:material/web:] Navigation")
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
        st.subheader(":primary[:material/monitoring:] Engagement")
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
        st.subheader(":primary[:material/person_outline:] Profil de la session")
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


entete, statut = st.columns([3, 1], vertical_alignment="center")
entete.title("Probabilité d’achat")
entete.caption("Décrivez une session e-commerce pour estimer ses chances de conversion.")
etat = appeler_api("GET", "/health")
with statut.container(horizontal=True, horizontal_alignment="right"):
    if etat and etat.get("model_loaded"):
        st.badge(f"API connectée · v{etat.get('model_version', 'inconnue')}", icon=":material/check_circle:", color="green")
    elif etat:
        st.badge("Modèle indisponible", color="orange")
    else:
        st.badge("API indisponible", color="red")

with st.form("session", border=False):
    donnees = saisir_session()
    action, exemple = st.columns([2, 1])
    predire = action.form_submit_button("Prédire", type="primary", width="stretch", icon=":material/auto_graph:")
    exemple.form_submit_button("Réinitialiser", width="stretch", icon=":material/restart_alt:",
                               on_click=reinitialiser)

if predire and etat is not None:
    resultat = appeler_api("POST", "/predict", donnees)
    if resultat is not None:
        afficher_prediction(resultat)

# 4.4.d — Ces limites restent visibles, même lorsque l’API est indisponible.
st.info("La probabilité d’achat est une estimation, pas une certitude. "
        "Les prédictions sont moins fiables en janvier et en avril, deux mois absents de l’entraînement.",
        icon=":material/info:")
