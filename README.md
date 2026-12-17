# Machine Learning
TP A - Winner, Widad, Doralie, Kevin

1. Présentation du projet
 Ce projet consiste à développer une solution de Machine Learning permettant de prédire la probabilité qu'une session de navigation sur un site e-commerce aboutisse à un achat.

L'objectif est d'aider les équipes marketing à identifier les visiteurs présentant une forte intention d'achat afin de mieux cibler leurs actions commerciales.

Le projet repose sur le dataset Online Shoppers Purchasing Intention provenant du dépôt UCI Machine Learning Repository (dataset n°468).
2. Technologies utilisées
- Python et Pandas : manipulation et préparation des données.
- NumPy : calcul numérique.
- Scikit-learn : entraînement et évaluation des modèles.
- TensorFlow / Keras : construction du réseau de neurones.
- Joblib : sérialisation du modèle.
- FastAPI : exposition du modèle sous forme d'API REST.
- Pydantic : validation des données entrantes.
- Streamlit : interface utilisateur.
- Pytest : tests automatisés.
- Docker Compose : conteneurisation de l'application.

3. Modèle retenu
Après comparaison de plusieurs algorithmes, le groupe a retenu le Random Forest optimisé.

Ses principaux paramètres sont :
- n_estimators = 200
- max_depth = 12
- min_samples_leaf = 10
- max_features = 0.5
- class_weight = "balanced_subsample"
Le seuil de décision retenu est de 0,63, déterminé à partir des prédictions hors échantillon sur le jeu de développement.

4. Installation et lancement

Depuis le dossier du projet :
# Créer l'environnement virtuel
python -m venv .venv

# Activer sous Windows
.venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt


Depuis le dossier app/ :
# 1. Entraîner et sauvegarder le modèle
python train_model.py

# 2. Lancer l'API
uvicorn api.main:app --reload

# 3. Lancer l'interface Streamlit
streamlit run webapp/app.py

# 4. Exécuter les tests
pytest -q

L'API est accessible à l'adresse http://127.0.0.1:8010 (documentation Swagger : http://127.0.0.1:8010/docs) et l'interface Streamlit à l'adresse http://localhost:8501.

5. Limites du projet
Le modèle fournit une probabilité d'achat et non une certitude. Il ne démontre aucune relation de causalité entre le comportement des visiteurs et leur décision d'achat.

Les données couvrent une seule année et ne contiennent ni identifiant client, ni historique individuel, ni informations détaillées sur les produits ou les campagnes marketing.