"""SkyAvis : préparation des données, entraînement et évaluation.
Entrées : train.csv, test.csv. Sortie : modele.joblib.
Lancement : python train.py
"""
# Bibliothèques
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# Lit un fichier, retire les identifiants et sépare les variables (X) de la cible (y)
def charger(fichier):
    df = pd.read_csv(fichier)
    df = df.drop(columns=["Unnamed: 0", "id"], errors="ignore")  # identifiants inutiles
    y = (df.pop("satisfaction") == "satisfied").astype(int)      # 1 = satisfait
    return df, y


# Données : 80 % de train.csv pour apprendre, 20 % pour valider ; test.csv reste à part
X, y = charger("train.csv")
X_test, y_test = charger("test.csv")
X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# Repérage des colonnes textuelles et numériques
texte = X.select_dtypes(exclude="number").columns.tolist()
nombres = X.select_dtypes(include="number").columns.tolist()

# Le prétraitement est dans le pipeline : il n'apprend que sur les données d'entraînement
prep = ColumnTransformer([
    ("num", Pipeline([("vides", SimpleImputer(strategy="median")),
                      ("echelle", StandardScaler())]), nombres),
    ("cat", OneHotEncoder(handle_unknown="ignore"), texte),
])

# Deux modèles réglés par validation croisée (3 parties) selon le F1
modeles = {
    "Régression logistique": GridSearchCV(
        Pipeline([("prep", prep), ("clf", LogisticRegression(max_iter=1000))]),
        {"clf__C": [0.1, 1, 10]}, scoring="f1", cv=3),
    "Random Forest": GridSearchCV(
        Pipeline([("prep", prep), ("clf", RandomForestClassifier(random_state=42, n_jobs=-1))]),
        {"clf__n_estimators": [100], "clf__max_depth": [12, 20]}, scoring="f1", cv=3),
}

# Entraînement et mesures sur la validation
resultats = {}
for nom, recherche in modeles.items():
    recherche.fit(X_train, y_train)
    pred = recherche.predict(X_val)
    proba = recherche.predict_proba(X_val)[:, 1]
    resultats[nom] = {"Accuracy": accuracy_score(y_val, pred),
                      "F1": f1_score(y_val, pred),
                      "ROC-AUC": roc_auc_score(y_val, proba)}
    print(nom, resultats[nom])

# Choix sur la validation, puis une seule évaluation sur le test
# Choix du meilleur modèle
meilleur = max(resultats, key=lambda n: resultats[n]["F1"])
modele = modeles[meilleur].best_estimator_
pred = modele.predict(X_test)
test = {"Accuracy": accuracy_score(y_test, pred),
        "F1": f1_score(y_test, pred),
        "ROC-AUC": roc_auc_score(y_test, modele.predict_proba(X_test)[:, 1])}
print("Meilleur modèle :", meilleur, "| Test :", test)

# Importance des variables : baisse du F1 quand on mélange une colonne
imp = permutation_importance(modele, X_val.sample(3000, random_state=42),
                             y_val.sample(3000, random_state=42),
                             scoring="f1", n_repeats=3, random_state=42)

# Sauvegarde du modèle et des résultats pour le site
joblib.dump({
    "modele": modele, "nom": meilleur, "validation": resultats, "test": test,
    "matrice": confusion_matrix(y_test, pred),
    "importance": pd.Series(imp.importances_mean, index=X.columns).sort_values(ascending=False),
}, "modele.joblib")
print("Fichier modele.joblib créé.")
