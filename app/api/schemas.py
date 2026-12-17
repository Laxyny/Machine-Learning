"""
Contrat d'entrée / sortie de l'API (Pydantic) — Jour 4, activité 4.2.

La validation est faite ICI, avant toute prédiction : types, bornes, valeurs autorisées.
Une requête invalide reçoit une réponse 422 détaillée au lieu d'une prédiction absurde.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

MOIS = Literal["Jan", "Feb", "Mar", "Apr", "May", "June", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
TYPES_VISITEUR = Literal["Returning_Visitor", "New_Visitor", "Other"]


EXEMPLE = {
    "Administrative": 2,
    "Administrative_Duration": 45.0,
    "Informational": 0,
    "Informational_Duration": 0.0,
    "ProductRelated": 25,
    "ProductRelated_Duration": 900.0,
    "BounceRates": 0.01,
    "ExitRates": 0.03,
    "PageValues": 12.5,
    "SpecialDay": 0.0,
    "Month": "Nov",
    "OperatingSystems": 2,
    "Browser": 2,
    "Region": 1,
    "TrafficType": 2,
    "VisitorType": "Returning_Visitor",
    "Weekend": False,
}


class PredictionInput(BaseModel):
    
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": EXEMPLE})

    
    Administrative: int = Field(ge=0, description="Nombre de pages administratives vues")
    Informational: int = Field(ge=0, description="Nombre de pages d'information vues")
    ProductRelated: int = Field(ge=0, description="Nombre de pages produits vues")

    
    Administrative_Duration: float = Field(ge=0, description="Durée sur les pages administratives (s)")
    Informational_Duration: float = Field(ge=0, description="Durée sur les pages d'information (s)")
    ProductRelated_Duration: float = Field(ge=0, description="Durée sur les pages produits (s)")

    
    BounceRates: float = Field(ge=0, le=1, description="Taux de rebond moyen des pages visitées (0 à 1)")
    ExitRates: float = Field(ge=0, le=1, description="Taux de sortie moyen des pages visitées (0 à 1)")

    
    PageValues: float = Field(ge=0, description="Valeur moyenne des pages visitées avant conversion")
    SpecialDay: float = Field(ge=0, le=1, description="Proximité d'une date spéciale (0 = loin, 1 = jour J)")

    
    Month: MOIS = Field(description="Mois de la session")
    VisitorType: TYPES_VISITEUR = Field(description="Type de visiteur")

    
    OperatingSystems: int = Field(ge=1, description="Code du système d'exploitation")
    Browser: int = Field(ge=1, description="Code du navigateur")
    Region: int = Field(ge=1, description="Code de la région géographique")
    TrafficType: int = Field(ge=1, description="Code du type de trafic")

    
    Weekend: bool = Field(description="Session le week-end (true) ou en semaine (false)")


class PredictionOutput(BaseModel):
    """Réponse de POST /predict (fournie)."""
    purchase_probability: float
    predicted_purchase: bool
    decision_threshold: float
    model_version: str
    warnings: list[str] = []
