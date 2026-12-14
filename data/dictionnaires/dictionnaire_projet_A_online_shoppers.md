# Projet A — Online Shoppers Purchasing Intention (UCI #468)

Fichier : `data/processed/projet_A/online_shoppers_intention.csv` — 12 330 lignes × 18 colonnes, 1 ligne = 1 session, aucune valeur manquante, 125 doublons exacts.

| Colonne | Type | Rôle | Description | Remarques |
|---|---|---|---|---|
| `Administrative` | entier | explicative | Nombre de pages de type administratif (compte, contact...) vues pendant la session |  |
| `Administrative_Duration` | réel (s) | explicative | Temps total passé sur les pages administratives | très asymétrique |
| `Informational` | entier | explicative | Nombre de pages informationnelles (à propos, aide...) vues |  |
| `Informational_Duration` | réel (s) | explicative | Temps total sur les pages informationnelles | ≈ 80 % de zéros |
| `ProductRelated` | entier | explicative | Nombre de pages produits vues |  |
| `ProductRelated_Duration` | réel (s) | explicative | Temps total sur les pages produits | très asymétrique ; valeurs extrêmes plausibles |
| `BounceRates` | réel [0;1] | explicative | Taux de rebond moyen (Google Analytics) des pages visitées | corrélé à ExitRates (r = 0,91) |
| `ExitRates` | réel [0;1] | explicative | Taux de sortie moyen (Google Analytics) des pages visitées |  |
| `PageValues` | réel | explicative | Valeur moyenne (Google Analytics) des pages visitées avant une transaction | variable la plus prédictive ; construite autour des transactions : prudence causale |
| `SpecialDay` | réel [0;1] | explicative | Proximité d'un jour spécial (fête des mères, Saint-Valentin...) | majoritairement 0 |
| `Month` | catégorielle | explicative | Mois de la session | Jan et Apr ABSENTS ; juin codé 'June' |
| `OperatingSystems` | catégorielle codée (entier) | explicative | Système d'exploitation (code sans libellé) | à encoder comme catégorie |
| `Browser` | catégorielle codée (entier) | explicative | Navigateur (code sans libellé) | modalités rares (Browser=9 : 1 session) |
| `Region` | catégorielle codée (entier) | explicative | Région du visiteur (code sans libellé) |  |
| `TrafficType` | catégorielle codée (entier) | explicative | Source de trafic (code sans libellé) | modalités rares |
| `VisitorType` | catégorielle | explicative | Type de visiteur |  |
| `Weekend` | booléen | explicative | Session pendant le week-end |  |
| `Revenue` | booléen | CIBLE | La session s'est terminée par un achat | classes déséquilibrées |
