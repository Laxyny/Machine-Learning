"""
Tests automatisés de l'API — Jour 4, activité 4.5.

Lancement (depuis app/, après python train_model.py) :
    pytest -q
TestClient appelle l'API sans lancer de serveur.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app, model

client = TestClient(app)
avec_modele = pytest.mark.skipif(model is None, reason="modèle absent : lancez python train_model.py")

EXEMPLE = {"Administrative": 2, "Administrative_Duration": 45.0, "Informational": 0, "Informational_Duration": 0.0,
           "ProductRelated": 25, "ProductRelated_Duration": 900.0, "BounceRates": 0.01, "ExitRates": 0.03,
           "PageValues": 12.5, "SpecialDay": 0.0, "Month": "Nov", "OperatingSystems": 2, "Browser": 2,
           "Region": 1, "TrafficType": 2, "VisitorType": "Returning_Visitor", "Weekend": False}


def test_health():
    """Fourni."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def proba(session: dict) -> float:
    r = client.post("/predict", json=session)
    assert r.status_code == 200, r.text
    return r.json()["purchase_probability"]


# 4.5.a — Prédiction valide : 200, bon format, probabilité entre 0 et 1, décision cohérente avec le seuil
@avec_modele
def test_prediction_valide():
    r = client.post("/predict", json=EXEMPLE)
    assert r.status_code == 200
    rep = r.json()
    for champ in ["purchase_probability", "predicted_purchase", "decision_threshold", "model_version", "warnings"]:
        assert champ in rep
    assert 0 <= rep["purchase_probability"] <= 1
    assert isinstance(rep["predicted_purchase"], bool)
    assert rep["predicted_purchase"] == (rep["purchase_probability"] >= rep["decision_threshold"])
    assert rep["warnings"] == []          # novembre a été vu à l'entraînement


# 4.5.b — Valeur hors bornes ou non autorisée -> 422
@pytest.mark.parametrize("champ, valeur", [
    ("BounceRates", 1.5),        # taux > 1
    ("ProductRelated", -3),      # nombre de pages négatif
    ("Month", "Janvier"),        # mois hors de la liste
    ("VisitorType", "VIP"),      # type de visiteur inconnu
])
def test_valeur_invalide(champ, valeur):
    r = client.post("/predict", json={**EXEMPLE, champ: valeur})
    assert r.status_code == 422
    assert champ in str(r.json()["detail"])


# 4.5.c — Champ manquant -> 422
def test_champ_manquant():
    session = {k: v for k, v in EXEMPLE.items() if k != "Month"}
    r = client.post("/predict", json=session)
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "missing"


# 4.5.d — Champ en trop (la cible !) -> 422
def test_champ_en_trop():
    r = client.post("/predict", json={**EXEMPLE, "Revenue": True})
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "extra_forbidden"


# 4.5.e — Cohérence métier : une session engagée doit être plus probable qu'un rebond
@avec_modele
def test_coherence_metier():
    engagee = {**EXEMPLE, "ProductRelated": 40, "ProductRelated_Duration": 1800.0, "PageValues": 80.0}
    rebond = {**EXEMPLE, "Administrative": 0, "Administrative_Duration": 0.0, "ProductRelated": 1,
              "ProductRelated_Duration": 0.0, "BounceRates": 0.2, "ExitRates": 0.2, "PageValues": 0.0}
    assert proba(engagee) > proba(rebond)


# 4.5.e (suite) — Un mois absent de l'entraînement donne une prédiction, mais avec un avertissement
@avec_modele
def test_avertissement_mois_inconnu():
    r = client.post("/predict", json={**EXEMPLE, "Month": "Jan"})
    assert r.status_code == 200
    assert any("Jan" in w for w in r.json()["warnings"])
