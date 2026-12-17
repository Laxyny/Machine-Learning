# Machine Learning — Projet A : prédire la conversion d'une session e-commerce

**Auteurs :** Winner, Widad, Doralie, Kevin — Mastère Dév, Data & IA, IPSSI.
(Détail des contributions par jour : [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md).)

## 1. Objectif et limites

Ce projet prédit la **probabilité qu'une session de navigation sur un site e-commerce aboutisse à un achat**.
L'objectif est d'aider les équipes marketing à repérer les visiteurs à forte intention d'achat pour mieux
cibler leurs actions commerciales, à partir du comportement de navigation (données UCI *Online Shoppers
Purchasing Intention*, dataset n° 468 : 12 330 sessions, 17 variables brutes).

Le modèle retenu est un **Random Forest optimisé** (`n_estimators=200`, `max_depth=12`,
`min_samples_leaf=10`, `max_features=0.5`, `class_weight="balanced_subsample"`) dans un **Pipeline complet**
(préparation + modèle) sérialisé avec joblib. Le **seuil de décision est 0,63**, choisi par F1 maximal sur
des probabilités hors échantillon (validation croisée sur le jeu de développement), jamais sur le test.

**Limites :**

- Une probabilité n'est pas une certitude : le modèle ne démontre aucune relation de causalité.
- Les données couvrent **une seule année** et ne contiennent ni identifiant client, ni historique
  individuel, ni détail sur les produits ou les campagnes marketing.
- **Janvier et avril sont absents des données d'entraînement** : l'API accepte ces mois mais renvoie un
  avertissement (« prédiction moins fiable »).
- `PageValues` domine les prédictions ; elle n'est connue que pendant la session.
- Le seuil maximise le F1, pas un coût métier réel ; saisonnalité, refonte du site ou nouvelles campagnes
  peuvent provoquer une dérive (data drift / model drift) à surveiller.

## 2. Structure du dépôt

```text
.
├── README.md                    présentation, installation, lancement, exemple curl, performances, captures
├── CONTRIBUTIONS.md             qui a fait quoi, jour par jour
├── Note méthodologique.pdf      note méthodologique (démarche, résultats, limites, MLOps) — étape 4.6.b
├── requirements.txt             dépendances complètes (notebooks + application)
├── TP_PROJET_A_MACHINE_LEARNING.pdf
├── notebooks/tp/
│   ├── TP_J1_A.ipynb            J1 : exploration, variables dérivées, premiers modèles
│   ├── TP_J2_A.ipynb            J2 : comparaison des pipelines, segmentation K-Means
│   └── TP_J3_A.ipynb            J3 : validation croisée, optimisation, MLP, évaluation
├── outputs/
│   ├── J1/                      dataset_clean.csv, tableau_qualite.csv
│   ├── J2/                      tableau_comparatif.csv, segments.csv
│   └── J3/                      comparaison_ml_dl.csv
├── models/
│   └── modele_optimise.joblib   modèle du J3 (référence)
├── app/                         application du Jour 4
│   ├── train_model.py           4.1 — entraîne et sérialise le Pipeline complet
│   ├── exemple.json             requête d'exemple pour curl
│   ├── api/
│   │   ├── features.py          variables calculées, partagées entraînement / API
│   │   ├── schemas.py           4.2.a — contrat Pydantic d'entrée / sortie
│   │   └── main.py              4.2.b-c et 4.3.a — /health, POST /predict, erreurs 503 / 422 / 500
│   ├── webapp/app.py            4.4 — interface Streamlit qui appelle l'API
│   ├── tests/                   4.5 — tests pytest de l'API et de l'interface
│   ├── models/
│   │   ├── model.joblib         Pipeline sérialisé (généré par train_model.py)
│   │   └── model.json           fiche du modèle : version, seuil, métriques de test
│   ├── Dockerfile, docker-compose.yml   déploiement (bonus)
│   └── requirements.txt         sous-ensemble des dépendances pour l'application
├── preuves_J4/
│   ├── recette_api.md           recette commentée de l'API (étape 4.3.b)
│   └── captures/                captures d'écran de /docs et de la WebApp
└── data/
    ├── dictionnaires/           dictionnaire des variables du projet A
    ├── processed/projet_A/      données nettoyées utilisées par train_model.py
    └── samples/                 échantillons d'autres projets
```

## 3. Installation

Python 3.12 recommandé (testé avec Python 3.12 et les versions épinglées de `requirements.txt`).

Depuis la racine du dépôt :

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Pour n'installer que l'application (API + WebApp + tests), `pip install -r app/requirements.txt` suffit.

## 4. Commandes de lancement, dans l'ordre

Toutes les commandes se lancent **depuis le dossier `app/`**, avec l'environnement activé.

```bash
cd app

# 1. Entraîner et sérialiser le modèle -> app/models/model.joblib et app/models/model.json
python train_model.py

# 2. Lancer l'API (terminal 1) -> http://127.0.0.1:8000/docs
uvicorn api.main:app --reload

# 3. Lancer l'interface Streamlit (terminal 2) -> http://localhost:8501
streamlit run webapp/app.py

# 4. Exécuter les tests
pytest -q
```

- `model.joblib` et `model.json` sont déjà fournis dans `app/models/` ; `python train_model.py` les
  régénère à l'identique (mêmes métriques que le J3).
- L'API doit être démarrée **avant** d'utiliser la WebApp : l'interface appelle `/health` puis
  `POST /predict` par HTTP et n'importe jamais joblib.
- Si le port 8000 est déjà occupé, lancez l'API sur un autre port, par exemple
  `uvicorn api.main:app --port 8010`, et indiquez la même adresse à la WebApp :

  ```bash
  # bash / macOS / Linux
  API_URL=http://127.0.0.1:8010 streamlit run webapp/app.py
  ```

  ```powershell
  # Windows PowerShell
  $env:API_URL = "http://127.0.0.1:8010"; streamlit run webapp/app.py
  ```

La documentation interactive de l'API est disponible sur `/docs` (Swagger UI) et la spécification
OpenAPI sur `/openapi.json`.

## 5. Exemple de requête curl et réponse réelle

Depuis `app/`, avec l'API démarrée sur le port 8000 :

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d @exemple.json
```

Le fichier `app/exemple.json` contient une session réaliste de novembre :

```json
{
  "Administrative": 2, "Administrative_Duration": 45.0,
  "Informational": 0, "Informational_Duration": 0.0,
  "ProductRelated": 25, "ProductRelated_Duration": 900.0,
  "BounceRates": 0.01, "ExitRates": 0.03,
  "PageValues": 12.5, "SpecialDay": 0.0,
  "Month": "Nov", "OperatingSystems": 2, "Browser": 2,
  "Region": 1, "TrafficType": 2,
  "VisitorType": "Returning_Visitor", "Weekend": false
}
```

**Réponse réelle (HTTP 200) :**

```json
{"purchase_probability":0.7896721784809805,"predicted_purchase":true,"decision_threshold":0.63,"model_version":"1.0.0","warnings":[]}
```

La probabilité 0,79 dépasse le seuil 0,63 : l'achat est prédit. Les cas d'erreur sont vérifiés dans
[`preuves_J4/recette_api.md`](preuves_J4/recette_api.md) : valeur hors bornes (`BounceRates = 1.5`),
champ manquant (`PageValues` retiré) ou champ en trop (`Revenue` ajouté) → **422** ; mois inconnu
(`Month = "Jan"`) → **200** avec un avertissement. Si le modèle est absent, `/predict` répond **503**
et une erreur interne répond **500** sans exposer de trace Python.

## 6. Performances de test du modèle retenu

Modèle `1.0.0`, évalué sur le **jeu de test** (2 466 sessions, 20 % stratifié, `random_state=42`),
jamais utilisé pour l'entraînement ni pour le choix du seuil :

| Métrique | Valeur |
|---|---|
| Accuracy | 0,8917 |
| Precision (classe achat) | 0,6347 |
| Recall (classe achat) | 0,7094 |
| F1 (classe achat) | 0,6700 |
| ROC-AUC | 0,9303 |

Seuil de décision : **0,63**. Effectif : 9 864 sessions de développement (taux d'achat 15,47 %) et
2 466 de test. Détail complet dans `app/models/model.json`.

## 7. Captures d'écran

### WebApp Streamlit

Formulaire de saisie d'une session (valeurs initiales = exemple du contrat ; statut « API connectée ») :

![WebApp — formulaire de saisie](preuves_J4/captures/06_webapp_formulaire.jpg)

Résultat après « Prédire » : probabilité 78,97 %, décision « Achat prédit », seuil 63,00 %,
modèle v1.0.0 et limites affichées :

![WebApp — résultat de la prédiction](preuves_J4/captures/07_webapp_resultat.jpg)

### API — documentation Swagger `/docs`

Recette complète commentée : [`preuves_J4/recette_api.md`](preuves_J4/recette_api.md).

**1. Requête valide (exemple du contrat, `Month = "Nov"`) → 200**, probabilité 0,7897 ≥ seuil 0,63,
`predicted_purchase: true`, `warnings: []` :

![Requête valide 200](preuves_J4/captures/01_requete_valide_200.jpg)

**2. Valeur hors bornes (`BounceRates = 1.5`) → 422** `less_than_equal` :

![Hors bornes 422](preuves_J4/captures/02_hors_bornes_422.jpg)

**3. Champ manquant (`PageValues` retiré) → 422** `missing`, « Field required » :

![Champ manquant 422](preuves_J4/captures/03_champ_manquant_422.jpg)

**4. Champ en trop (`Revenue = 1` ajouté) → 422** `extra_forbidden`, la cible n'entre jamais dans l'API :

![Champ en trop 422](preuves_J4/captures/04_champ_en_trop_422.jpg)

**5. Mois inconnu du modèle (`Month = "Jan"`) → 200** avec l'avertissement « Mois « Jan » absent des
données d'entraînement : prédiction moins fiable. » :

![Mois inconnu 200](preuves_J4/captures/05_mois_inconnu_jan_200.jpg)

## 8. Auteurs

| Membre | Contributions principales |
|---|---|
| **Winner** | J1 : 1.5 et complémentaires C1.1–C1.2 ; J2 : 2.4 (segmentation K-Means) ; J3 : 3.1 et 3.2 (validation croisée, optimisation, seuil) ; J4 : 4.2 et 4.3 (contrat Pydantic, API, erreurs, recette et captures). |
| **Widad** | J1 : 1.2 et 1.3 ; J2 : 2.3 et 2.5 ; J3 : 3.5 et 3.6 ; J4 : 4.1 (entraînement et sérialisation du modèle). |
| **Doralie** | J1 : 1.1 ; J2 : 2.1 ; J3 : 3.6 et complémentaire C3.1 ; J4 : note méthodologique, finalisation du README et questions de recul. |
| **Kevin** | J1 : 1.4 ; J2 : 2.2 ; J3 : 3.3 et 3.4 ; J4 : 4.4 (interface Streamlit et feuille de style). |

Projet réalisé dans le cadre du TP *Projet A – Conversion e-commerce*, IPSSI — Mastère Dév, Data & IA.
