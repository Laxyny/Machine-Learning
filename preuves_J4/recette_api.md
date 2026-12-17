# Recette manuelle de l'API — activité 4.3.b

Captures d'écran de **`/docs` (Swagger UI)** après avoir cliqué sur **Try it out** puis **Execute**
pour `POST /predict`, sur l'API réellement lancée (`uvicorn api.main:app`, port 8010 car le port
8000 de la VM est déjà occupé par un autre service).

| Cas | Requête envoyée | Statut | Résultat observé |
|---|---|---|---|
| 1. Requête valide (l'exemple du contrat) | 17 champs bruts, `Month = "Nov"` | **200** | probabilité **0,7897** ≥ seuil 0,63 → `predicted_purchase: true`, `warnings: []` |
| 2. Valeur hors bornes | `BounceRates = 1.5` | **422** | `less_than_equal` — « Input should be less than or equal to 1 » |
| 3. Champ manquant | `PageValues` retiré | **422** | `missing` — « Field required » sur `body.PageValues` |
| 4. Champ en trop | `Revenue = 1` ajouté | **422** | `extra_forbidden` — « Extra inputs are not permitted » (la cible n'entre jamais dans l'API) |
| 5. Bonus — mois inconnu du modèle | `Month = "Jan"` | **200** | probabilité 0,8150 + avertissement « Mois « Jan » absent des données d'entraînement : prédiction moins fiable. » |

---

## 1. Requête valide → 200 (probabilité 0,79, décision au seuil 0,63)

![Requête valide : 200, probabilité 0,7897, achat prédit](captures/01_requete_valide_200.jpg)

L'exemple affiché par le contrat est envoyé tel quel : la réponse contient
`purchase_probability = 0.7896721784809805`, `predicted_purchase = true` (0,79 ≥ 0,63),
`decision_threshold = 0.63`, `model_version = 1.0.0` et `warnings = []`. C'est le résultat attendu
par le TP (probabilité ≈ 0,79).

## 2. Valeur hors bornes → 422 (`BounceRates = 1.5`)

![BounceRates = 1.5 : 422 less_than_equal](captures/02_hors_bornes_422.jpg)

`BounceRates` est contraint dans `[0, 1]` par Pydantic : la requête est refusée **avant** toute
prédiction, avec le détail `type: less_than_equal`, `loc: [body, BounceRates]`,
`msg: Input should be less than or equal to 1`, `input: 1.5`. Le modèle n'est jamais appelé.

## 3. Champ manquant → 422 (`PageValues` retiré)

![Champ PageValues manquant : 422 missing Field required](captures/03_champ_manquant_422.jpg)

Sans `PageValues`, le contrat signale `type: missing`, `loc: [body, PageValues]`,
`msg: Field required`. Les 16 champs obligatoires sont donc bien exigés.

## 4. Champ en trop → 422 (`Revenue = 1` ajouté)

![Champ Revenue en trop : 422 extra_forbidden](captures/04_champ_en_trop_422.jpg)

`Revenue` (la cible) est refusé grâce à `extra="forbid"` : `type: extra_forbidden`,
`loc: [body, Revenue]`, `msg: Extra inputs are not permitted`. Aucune donnée cible ne peut fuiter
dans l'API.

## 5. Bonus — mois inconnu du modèle (`Month = "Jan"`) → 200 + avertissement

![Month Jan : 200 avec avertissement métier](captures/05_mois_inconnu_jan_200.jpg)

Le contrat accepte tous les mois ; janvier n'ayant jamais été vu à l'entraînement, l'API répond
**200** avec `warnings: ["Mois « Jan » absent des données d'entraînement : prédiction moins fiable."]`
(étape 4.2.c : avertissement, pas erreur).
