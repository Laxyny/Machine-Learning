"""
Entraînement et sérialisation du modèle de production (Jour 4, activité 4.1).

Usage (depuis le dossier app/, environnement activé) :
    python train_model.py
Produit :
    models/model.joblib   le Pipeline COMPLET (préparation + modèle) : l'API lui donne des données BRUTES
    models/model.json     la fiche du modèle (version, données, métriques de test, seuil...)
"""
from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from api.features import CAT, NUM_LOG, NUM_STD, RAW_COLUMNS, ajouter_variables

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in [HERE, *HERE.parents] if (p / "data" / "processed").is_dir())
DATA = ROOT / "data" / "processed"
MODELS = HERE / "models"
SEED = 42
MODEL_VERSION = "1.0.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def construire_pipeline() -> Pipeline:
    """Pipeline COMPLET : variables calculées + préparation + Random Forest optimisé au J3."""
    preparation = ColumnTransformer([
        ("log_num", Pipeline([("log", FunctionTransformer(np.log1p, feature_names_out="one-to-one")),
                              ("scale", StandardScaler())]), NUM_LOG),
        ("num", StandardScaler(), NUM_STD),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20, sparse_output=False), CAT),
    ])
    return Pipeline([
        ("variables", FunctionTransformer(ajouter_variables)),   # fonction importée de api.features
        ("prep", preparation),
        ("model", RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_leaf=10,
                                         max_features=0.5, class_weight="balanced_subsample",
                                         n_jobs=-1, random_state=SEED)),
    ])


def main() -> None:
    # TODO 4.1.a — Charger les données du projet avec un chemin relatif à DATA.
    fichier = DATA / "projet_A" / "online_shoppers_intention.csv"
    donnees = pd.read_csv(fichier)
    X = donnees[RAW_COLUMNS]                    # données BRUTES : la préparation est dans le Pipeline
    y = donnees["Revenue"].astype(int)
    print(f"Données : {fichier.relative_to(ROOT)} ({len(donnees)} sessions, taux d'achat {y.mean():.1%})")

    # TODO 4.1.b — Reproduire EXACTEMENT le découpage du J3 (développement / test).
    # Mêmes découpages qu'au J1/J3 (60 / 20 / 20, stratifiés, graine 42) ; développement = train + validation.
    X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=0.20, stratify=y, random_state=SEED)
    X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.25, stratify=y_temp,
                                                      random_state=SEED)
    X_dev = pd.concat([X_train, X_val])
    y_dev = pd.concat([y_train, y_val])
    print(f"Développement {len(X_dev)} | test {len(X_test)}")

    # TODO 4.1.c — Construire le Pipeline COMPLET avec le modèle optimisé du J3 (et choisir le seuil hors-échantillon).
    modele = construire_pipeline()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    proba_oof = cross_val_predict(modele, X_dev, y_dev, cv=cv, method="predict_proba")[:, 1]
    seuils = np.round(np.linspace(0.05, 0.95, 91), 2)
    f1_oof = [f1_score(y_dev, (proba_oof >= s).astype(int), zero_division=0) for s in seuils]
    seuil = float(seuils[int(np.argmax(f1_oof))])
    print(f"Seuil retenu (F1 maximal hors-échantillon, sur le développement) : {seuil:.2f} "
          f"-> F1 {max(f1_oof):.3f}")

    # TODO 4.1.d — Entraîner sur le jeu de développement et évaluer UNE fois sur le test.
    modele.fit(X_dev, y_dev)
    proba_test = modele.predict_proba(X_test)[:, 1]
    pred_test = (proba_test >= seuil).astype(int)
    metriques = {
        "accuracy": round(float(accuracy_score(y_test, pred_test)), 4),
        "precision": round(float(precision_score(y_test, pred_test, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, pred_test, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, pred_test, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, proba_test)), 4),
    }
    print("Métriques de test :", metriques)

    # TODO 4.1.e — Sérialiser le Pipeline dans models/model.joblib et écrire la fiche models/model.json.
    fiche = {
        "model_name": "Random Forest optimisé — probabilité d'achat d'une session (projet A)",
        "model_version": MODEL_VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "scikit_learn": sklearn.__version__,
        "training_data": {
            "file": fichier.relative_to(ROOT).as_posix(),
            "sha256": sha256(fichier),
            "rows_development": int(len(X_dev)),
            "rows_test": int(len(X_test)),
            "purchase_rate": round(float(y.mean()), 4),
        },
        "split": {"test_size": 0.20, "stratify": "Revenue", "random_state": SEED},
        "input_features": RAW_COLUMNS,
        "months_seen_in_training": sorted(X_dev["Month"].unique().tolist()),
        "hyperparameters": {"n_estimators": 200, "max_depth": 12, "min_samples_leaf": 10,
                            "max_features": 0.5, "class_weight": "balanced_subsample"},
        "decision_threshold": seuil,
        "threshold_rule": "F1 maximal sur les probabilités hors-échantillon (validation croisée à 5 plis "
                          "sur le développement), jamais sur le test",
        "test_metrics": metriques,
        "limits": [
            "Une seule année de données ; janvier et avril absents de l'entraînement.",
            "PageValues domine : elle n'est connue que pendant la session et ne montre aucune causalité.",
            "Une probabilité n'est pas une certitude ; le seuil maximise le F1, pas un coût métier réel.",
            "À surveiller : saisonnalité, refonte du site, nouvelles campagnes (dérive).",
        ],
    }
    MODELS.mkdir(exist_ok=True)
    chemin_modele = MODELS / "model.joblib"
    joblib.dump(modele, chemin_modele, compress=3)
    (MODELS / "model.json").write_text(json.dumps(fiche, indent=2, ensure_ascii=False), encoding="utf-8")
    taille = chemin_modele.stat().st_size / 1e6
    print(f"Écrit : {chemin_modele.relative_to(HERE)} ({taille:.1f} Mo) et models/model.json")
    # 4.1.f : vérifier le rechargement dans un AUTRE processus (nouveau terminal, depuis app/) :
    #   python -c "import joblib; print(type(joblib.load('models/model.joblib')))"


if __name__ == "__main__":
    main()
