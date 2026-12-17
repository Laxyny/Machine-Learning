"""
API REST de prédiction — Jour 4, activités 4.2 et 4.3.

Lancement (depuis le dossier app/, après python train_model.py) :
    uvicorn api.main:app --reload
Documentation interactive : http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from .schemas import PredictionInput, PredictionOutput

BASE = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE / "models" / "model.joblib"
META_PATH = BASE / "models" / "model.json"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s — %(message)s")
log = logging.getLogger("api")

app = FastAPI(title="API — probabilité d'achat d'une session (projet A)", version="1.0.0")

# Le modèle est chargé UNE fois au démarrage ; s'il est absent, l'API démarre quand même (/health le signale).
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
meta = json.loads(META_PATH.read_text(encoding="utf-8")) if META_PATH.exists() else {"model_version": "absent"}


@app.get("/health")
def health() -> dict:
    """Fourni : état du service."""
    return {"status": "ok", "model_loaded": model is not None, "model_version": meta.get("model_version")}


# ── Gestion des erreurs (étape 4.3.a) ────────────────────────────────────────────────────────
def modele_disponible() -> None:
    """Lève un 503 tant que le modèle n'est pas chargé (service momentanément indisponible)."""
    if model is None:
        raise HTTPException(status_code=503,
                            detail="Modèle non chargé : lancez d'abord python train_model.py.")


@app.exception_handler(Exception)
async def erreur_interne(request: Request, exc: Exception) -> JSONResponse:
    """Filet de sécurité : trace complète côté serveur (logs), 500 générique côté client.

    Le client ne reçoit JAMAIS la trace Python ni le détail interne : seulement un message neutre.
    (Le 400 reste réservé aux règles métier ; le 422 est produit automatiquement par Pydantic.)
    """
    log.exception("Erreur interne non gérée sur %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Erreur interne du serveur."})


@app.post("/predict", response_model=PredictionOutput)
def predict(payload: PredictionInput) -> PredictionOutput:
    """Prédit la probabilité d'achat d'une session (requête validée par PredictionInput)."""
    modele_disponible()

    # 4.2.b — une ligne de données BRUTES : le Pipeline sérialisé fait variables + préparation + modèle
    X = pd.DataFrame([payload.model_dump()])
    proba = float(model.predict_proba(X)[0, 1])
    seuil = float(meta.get("decision_threshold", 0.5))

    # 4.2.c — avertissements métier : mois jamais vus pendant l'entraînement (Jan, Apr)
    avertissements: list[str] = []
    if payload.Month not in meta.get("months_seen_in_training", []):
        avertissements.append(f"Mois « {payload.Month} » absent des données d'entraînement : "
                              "prédiction moins fiable.")

    log.info("Prédiction : proba=%.4f seuil=%.2f decision=%s mois=%s",
             proba, seuil, proba >= seuil, payload.Month)
    return PredictionOutput(
        purchase_probability=proba,
        predicted_purchase=bool(proba >= seuil),
        decision_threshold=seuil,
        model_version=str(meta.get("model_version", "inconnue")),
        warnings=avertissements,
    )


# Complémentaire C4.1 — fiche du modèle
