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


# TODO 4.5.a — Test d'une prédiction valide : statut 200, format de la réponse, bornes de la valeur prédite.
# TODO 4.5.b — Test d'une valeur hors bornes -> 422.
# TODO 4.5.c — Test d'un champ manquant -> 422.
# TODO 4.5.d — Test d'un champ en trop -> 422.
# TODO 4.5.e — Test de cohérence métier (voir le document de TP).
