"""
Variables calculées — module PARTAGÉ entre l'entraînement (train_model.py) et l'API.

Fichier FOURNI complet : il reprend le code de préparation des cahiers J1 à J3.
Pourquoi un module et pas une fonction dans un notebook ? Un Pipeline sérialisé par joblib
ne contient que le NOM des fonctions qu'il utilise ; au rechargement (dans l'API), Python
doit pouvoir les importer. Une fonction définie dans un notebook est introuvable
(« AttributeError: Can't get attribute ... ») : on la place donc ici, dans un module importable.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Colonnes BRUTES attendues en entrée (dataset UCI #468, sans la cible Revenue)
RAW_COLUMNS = ["Administrative", "Administrative_Duration", "Informational", "Informational_Duration",
               "ProductRelated", "ProductRelated_Duration", "BounceRates", "ExitRates", "PageValues",
               "SpecialDay", "Month", "OperatingSystems", "Browser", "Region", "TrafficType",
               "VisitorType", "Weekend"]
NUM_LOG = ["Administrative_Duration", "Informational_Duration", "ProductRelated_Duration", "PageValues",
           "total_duration", "duree_par_page_produit"]
NUM_STD = ["Administrative", "Informational", "ProductRelated", "BounceRates", "ExitRates", "SpecialDay",
           "total_pages", "Weekend"]
CAT = ["Month", "VisitorType", "OperatingSystems", "Browser", "Region", "TrafficType"]


def ajouter_variables(df: pd.DataFrame) -> pd.DataFrame:
    """Même préparation qu'au J1 (activité 1.4.a) : codes en catégories, booléen en 0/1, variables dérivées."""
    d = df.copy()
    for c in ["OperatingSystems", "Browser", "Region", "TrafficType"]:
        d[c] = d[c].astype(str)
    d["Weekend"] = d["Weekend"].astype(int)
    d["total_pages"] = d[["Administrative", "Informational", "ProductRelated"]].sum(axis=1)
    d["total_duration"] = d[["Administrative_Duration", "Informational_Duration", "ProductRelated_Duration"]].sum(axis=1)
    d["duree_par_page_produit"] = d["ProductRelated_Duration"] / (d["ProductRelated"] + 1)
    return d
