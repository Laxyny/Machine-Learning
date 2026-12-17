# Machine Learning - Projet A : prédire la conversion d'une session e-commerce

**Auteurs** — Winner Isac KODJO, Widad MASGHAR, Doralie KAMDOUM MINLO et Kevin GREGOIRE.

[Répartition du travail par jour](CONTRIBUTIONS.md)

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

À la racine du dépôt, créez l'environnement avec `python -m venv .venv`. Activez-le dans chaque terminal avant de passer dans `app/`.

| Terminal | Commande d'activation |
|---|---|
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
| macOS / Linux | `source .venv/bin/activate` |

Installez les dépendances une seule fois depuis la racine avec `python -m pip install -r requirements.txt`.
Pour l'application seule (API, WebApp et tests), `python -m pip install -r app/requirements.txt` suffit.

## 4. Commandes de lancement, dans l'ordre

Dans chaque terminal, lancez `cd app` depuis la racine après avoir activé l'environnement.
Laissez les terminaux 1 et 2 ouverts pendant les essais.

| Étape | Terminal | Commande |
|---|---|---|
| 1. Réentraîner le modèle (facultatif) | 1 | `python train_model.py` |
| 2. Démarrer l'[API](http://127.0.0.1:8000/docs) | 1 | `python -m uvicorn api.main:app --reload` |
| 3. Ouvrir l'[interface Streamlit](http://localhost:8501) | 2 | `python -m streamlit run webapp/app.py` |
| 4. Exécuter les tests | 3 | `python -m pytest -q` |

- Le dépôt contient déjà `app/models/model.joblib` et `app/models/model.json`. L'étape 1 remplace ces deux fichiers.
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

Dans le terminal 3, depuis `app/`, envoyez [`exemple.json`](app/exemple.json) à l'API.
Si vous avez changé le port de l'API, remplacez `8000` par le port choisi.

**Windows PowerShell**

```powershell
curl.exe -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d "@exemple.json"
```

**Bash (macOS / Linux)**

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

**Réponse obtenue avec le modèle 1.0.0 (HTTP 200)**

```json
{"purchase_probability":0.7896721784809806,"predicted_purchase":true,"decision_threshold":0.63,"model_version":"1.0.0","warnings":[]}
```

Pour cette session, le modèle estime la probabilité d'achat à **78,97 %**. Elle dépasse le seuil de **63 %**,
donc l'API renvoie `predicted_purchase: true`. Les dernières décimales de la probabilité peuvent varier légèrement.

Les cas d'erreur sont vérifiés dans
[`preuves_J4/recette_api.md`](preuves_J4/recette_api.md) : valeur hors bornes (`BounceRates = 1.5`),
champ manquant (`PageValues` retiré) ou champ en trop (`Revenue` ajouté) → **422** ; mois inconnu
(`Month = "Jan"`) → **200** avec un avertissement. Si le modèle est absent, `/predict` répond **503**
et une erreur interne répond **500** sans exposer de trace Python.

## 6. Performances de test du modèle retenu

Le Random Forest `1.0.0` a été entraîné sur 9 864 sessions de développement. Le seuil de **0,63**
a été choisi par validation croisée sur ces sessions. Les **2 466 sessions de test** ont été réservées
à l'évaluation finale (20 % des données, découpage stratifié sur `Revenue`, `random_state=42`).

| Métrique | Valeur |
|---|---|
| Accuracy | 0,8917 |
| Precision (classe achat) | 0,6347 |
| Recall (classe achat) | 0,7094 |
| F1 (classe achat) | 0,6700 |
| ROC-AUC | 0,9303 |

Le modèle repère **70,94 % des sessions avec achat**. Parmi les sessions pour lesquelles il prédit
un achat, **63,47 %** se terminent effectivement par un achat.

Les résultats sont enregistrés dans le champ `test_metrics` de la [fiche du modèle](app/models/model.json).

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
