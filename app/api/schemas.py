"""
Contrat d'entrée / sortie de l'API (Pydantic) — Jour 4, activité 4.2.

La validation est faite ICI, avant toute prédiction : types, bornes, valeurs autorisées.
Une requête invalide reçoit une réponse 422 détaillée au lieu d'une prédiction absurde.
"""
from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# TODO 4.2.a — Déclarer le contrat d'entrée : types, bornes (Field(ge=..., le=...)), valeurs autorisées (Literal),
#              extra="forbid" (champ inconnu refusé) et un exemple (json_schema_extra).


class PredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ProductRelated: int = Field(ge=0, description="Nombre de pages produits vues")
    BounceRates: float = Field(ge=0, le=1)
    Month: Literal["Jan", "Feb", "Mar", "Apr", "May", "June", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    # ... compléter : les 17 colonnes brutes de RAW_COLUMNS (api/features.py)


class PredictionOutput(BaseModel):
    """Réponse de POST /predict (fournie)."""
    purchase_probability: float
    predicted_purchase: bool
    decision_threshold: float
    model_version: str
    warnings: list[str] = []
