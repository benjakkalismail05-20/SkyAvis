# SkyAvis : prédiction de la satisfaction des passagers (Sujet 10)

Groupe : CHAJIA Youssef, BELAA Mohamed, BENJAKKAL Ismail, OUAAZIZ Fatima-Zahra. Encadrant : Pr. Hissou.

Site en ligne : https://skyavis-r3nzwrhcf6kvjuyma5wpcm.streamlit.app/?embed=true

## Données
Kaggle, « Airline Passenger Satisfaction » :
https://www.kaggle.com/datasets/teejmahal20/airline-passenger-satisfaction
Télécharger (compte gratuit), extraire, puis placer train.csv et test.csv dans ce dossier.

## Fichiers
- train.py : préparation, entraînement, évaluation ; crée modele.joblib
- app.py : site web
- requirements.txt : bibliothèques

## Reproduire les résultats (Python 3.12)
    python -m pip install -r requirements.txt
    python train.py
    python -m streamlit run app.py

Les découpages et la forêt utilisent random_state=42. Les scores s'affichent dans le terminal
et dans l'onglet Performance. Résultats obtenus sur le test : Accuracy 0,962 ; F1 0,957 ; ROC-AUC 0,994.

La remise à zéro des avis demande un secret `code_admin` (fichier .streamlit/secrets.toml).
