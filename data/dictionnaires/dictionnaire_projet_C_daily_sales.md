# Projet C — daily_sales.csv (fichier DÉRIVÉ)

Construit par `prepare_data.py` (règles R1 à R8 décrites dans le document de TP). Toutes les colonnes hors `date` sont dérivées.

| Colonne | Type | Rôle | Description | Remarques |
|---|---|---|---|---|
| `date` | date | temps | Jour calendaire | calendrier complété |
| `revenue` | réel (£) | CIBLE (prévision) | Somme de Quantity x UnitPrice des lignes retenues (règles R1-R6) | DÉRIVÉE |
| `quantity` | entier | dérivée | Somme des quantités | DÉRIVÉE |
| `n_lines` | entier | dérivée | Nombre de lignes de facture retenues | DÉRIVÉE |
| `n_invoices` | entier | dérivée | Nombre de factures distinctes | DÉRIVÉE ; inconnue à l'avance (fuite si utilisée pour prévoir) |
| `n_customers` | entier | dérivée | Nombre de clients identifiés distincts | DÉRIVÉE |
| `has_sales` | 0/1 | dérivée | 1 si au moins une facture retenue ce jour | DÉRIVÉE |
| `day_of_week` | entier 0-6 | dérivée | Jour de la semaine (0 = lundi) | DÉRIVÉE |
| `is_partial_day` | 0/1 | dérivée | 1 pour le 2011-12-09, partiel (jusqu'à 12:50) | DÉRIVÉE |
