"""SkyAvis : application web de prédiction de la satisfaction des passagers.
Nécessite modele.joblib (créé par train.py) et train.csv.
Lancement : python -m streamlit run app.py
"""
# Bibliothèques
import os
from math import asin, cos, radians, sin, sqrt
from urllib.parse import quote

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="SkyAvis", page_icon="✈️", layout="wide")


# Chargement du modèle (gardé en mémoire)
@st.cache_resource
def charger_modele():
    return joblib.load("modele.joblib")


# Chargement des données pour les graphiques
@st.cache_data
def charger_donnees():
    return pd.read_csv("train.csv")


try:
    m, df = charger_modele(), charger_donnees()
except FileNotFoundError:
    st.error("Placez train.csv et test.csv dans ce dossier, puis lancez : python train.py")
    st.stop()

# Nom des colonnes du jeu de données et libellé affiché
SERVICES = {
    "Inflight wifi service": "Wifi à bord",
    "Departure/Arrival time convenient": "Horaires pratiques",
    "Ease of Online booking": "Réservation en ligne",
    "Gate location": "Emplacement de la porte",
    "Food and drink": "Repas et boissons",
    "Online boarding": "Embarquement en ligne",
    "Seat comfort": "Confort du siège",
    "Inflight entertainment": "Divertissement",
    "On-board service": "Service à bord",
    "Leg room service": "Espace pour les jambes",
    "Baggage handling": "Gestion des bagages",
    "Checkin service": "Enregistrement",
    "Inflight service": "Service en vol",
    "Cleanliness": "Propreté",
}

# Décor : avions dessinés en bleu transparent, lisibles en mode clair ou sombre
AVION = ("<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'>"
         "<path fill='#1e88e5' fill-opacity='0.13' transform='translate(60 60) rotate(45 50 50)' "
         "d='M46 5q4-6 8 0v32l40 24v9L54 58v24l12 9v6l-16-5-16 5v-6l12-9V58L6 70v-9l40-24z'/></svg>")
st.markdown(f"""<style>.stApp {{background-image: url("data:image/svg+xml,{quote(AVION)}");}}</style>""",
            unsafe_allow_html=True)

# Choix proposés dans le formulaire
AVIONS = ["Airbus A220", "Airbus A320", "Airbus A321neo", "Airbus A330", "Airbus A350",
          "Boeing 737", "Boeing 777", "Boeing 787", "Embraer E190", "ATR 72"]
VILLES = ["Casablanca, Maroc", "Rabat, Maroc", "Marrakech, Maroc", "Tanger, Maroc",
          "Agadir, Maroc", "Fès, Maroc", "Paris, France", "Madrid, Espagne",
          "Londres, Royaume-Uni", "Istanbul, Turquie", "Dubaï, Émirats arabes unis",
          "Montréal, Canada", "New York, États-Unis", "Dakar, Sénégal"]
# Coordonnées (latitude, longitude) des villes
GPS = {"Casablanca, Maroc": (33.37, -7.59), "Rabat, Maroc": (34.05, -6.75),
       "Marrakech, Maroc": (31.61, -8.04), "Tanger, Maroc": (35.73, -5.92),
       "Agadir, Maroc": (30.33, -9.41), "Fès, Maroc": (33.93, -4.98),
       "Paris, France": (49.01, 2.55), "Madrid, Espagne": (40.47, -3.56),
       "Londres, Royaume-Uni": (51.47, -0.45), "Istanbul, Turquie": (41.28, 28.75),
       "Dubaï, Émirats arabes unis": (25.25, 55.36), "Montréal, Canada": (45.47, -73.74),
       "New York, États-Unis": (40.64, -73.78), "Dakar, Sénégal": (14.67, -17.07)}


# Distance entre deux villes
def distance_miles(ville1, ville2):
    """Distance à vol d'oiseau (formule de haversine)."""
    lat1, lon1, lat2, lon2 = map(radians, GPS[ville1] + GPS[ville2])
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return round(2 * 3958.8 * asin(sqrt(h)))


FICHIER = "avis_ensaair.csv"

# Identité visuelle : logo
SVG_LOGO = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 120' width='120' height='120'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#38bdf8'/><stop offset='1' stop-color='#0b3d91'/></linearGradient></defs><circle cx='60' cy='60' r='58' fill='url(#g)' stroke='#fff' stroke-width='3'/><path d='M22 62 98 30 74 94 58 72Z' fill='#fff'/><path d='M58 72 98 30 50 66 52 88Z' fill='#cfe8ff'/><path d='m36 20 4 9 10 1-7 7 2 10-9-5-9 5 2-10-7-7 10-1Z' fill='#ffc83d'/></svg>"
LOGO = "data:image/svg+xml," + quote(SVG_LOGO)
# Design de la page (CSS)
st.markdown("""<style>
.block-container {max-width: 1100px; padding-top: 2.5rem;}
.hero {display:flex; flex-wrap:wrap; gap:24px; align-items:center; color:#fff; border-radius:24px;
       padding:34px 38px; background:linear-gradient(120deg,#071f4d,#0b63b6 60%,#38bdf8);}
.hero img {width:110px;}
.hero h1 {color:#fff; font-size:3.2rem; margin:0; padding:0;}
.hero p {margin:4px 0 0; font-size:1.2rem;}
.cartes {display:flex; flex-wrap:wrap; gap:12px; margin:14px 0 20px;}
.cartes div {flex:1 1 220px; padding:14px 18px; border-radius:16px; background:#38bdf81f;
             border-left:5px solid #ffc83d; font-weight:600;}
.pied {text-align:center; margin-top:30px; opacity:.75;}
[data-testid="stMetric"] {border:1px solid #38bdf866; border-radius:14px; padding:12px 18px;}
[data-testid="stFormSubmitButton"] button {width:100%; background:#0b63b6; border-color:#0b63b6; color:#fff;}
</style>""", unsafe_allow_html=True)
st.markdown(f'<div class="hero"><img src="{LOGO}" alt="Logo SkyAvis"><div><h1>SkyAvis</h1>'
            '<p>Votre avis prend de l’altitude.</p></div></div>'
            '<div class="cartes"><div>✈️ Vous volez, nous écoutons.</div>'
            '<div>⭐ Chaque note nous fait grandir.</div>'
            '<div>🌍 Un meilleur vol commence par votre voix.</div></div>', unsafe_allow_html=True)
st.sidebar.image(LOGO, width=120)


# Lecture des avis déjà enregistrés
def lire_avis():
    return pd.read_csv(FICHIER) if os.path.exists(FICHIER) else pd.DataFrame()


# Administration : remise à zéro protégée par un code secret
with st.sidebar:
    st.header("Administration")
    try:
        secret = st.secrets["code_admin"]
    except (KeyError, FileNotFoundError):
        secret = None
    saisi = st.text_input("Code administrateur", type="password")
    confirme = st.checkbox("Je confirme vouloir effacer tous les avis")
    autorise = confirme and secret is not None and saisi == str(secret)
    if st.button("Remettre le compteur à zéro", disabled=not autorise):
        if os.path.exists(FICHIER):
            os.remove(FICHIER)
        st.session_state.pop("ligne", None)
        st.rerun()

compteurs = st.empty()
onglet1, onglet2, onglet3 = st.tabs(["📝 Donner mon avis", "🔎 Explorer", "📊 Performance"])

# Formulaire : rien n’est traité avant la validation
with onglet1, st.form("avis"):
    with st.container(border=True):
        st.subheader("🛫 Votre vol")
        g, d = st.columns(2)
        numero = g.text_input("Numéro de vol", placeholder="ex. EN204")
        avion = d.selectbox("Type d’avion", AVIONS)
        depart = g.selectbox("Départ", VILLES, index=0, accept_new_options=True)
        arrivee = d.selectbox("Arrivée", VILLES, index=6, accept_new_options=True)
        manuel = g.number_input("Distance en miles (seulement pour une ville ajoutée)", 30, 10000, 1000)
    with st.container(border=True):
        st.subheader("🧍 Vous")
        g, d = st.columns(2)
        prenom = g.text_input("Prénom")
        nom_passager = d.text_input("Nom")
        st.caption("Votre nom est enregistré avec votre avis, pour ce projet scolaire.")
        a, b, c = st.columns(3)
        profil = {
            "Gender": a.selectbox("Genre", ["Female", "Male"],
                                  format_func={"Female": "Femme", "Male": "Homme"}.get),
            "Age": b.slider("Âge", 7, 85, 35),
            "Customer Type": c.selectbox("Fidélité", ["Loyal Customer", "disloyal Customer"],
                                         format_func={"Loyal Customer": "Fidèle",
                                                      "disloyal Customer": "Non fidèle"}.get),
            "Type of Travel": a.selectbox("Motif", ["Business travel", "Personal Travel"],
                                          format_func={"Business travel": "Professionnel",
                                                       "Personal Travel": "Personnel"}.get),
            "Class": b.selectbox("Classe", ["Eco", "Eco Plus", "Business"]),
            "Flight Distance": manuel,
            "Departure Delay in Minutes": c.number_input("Retard au départ (min)", 0, 1600, 0),
            "Arrival Delay in Minutes": c.number_input("Retard à l’arrivée (min)", 0, 1600, 0),
        }
    with st.container(border=True):
        st.subheader("⭐ Vos notes (0 = non concerné, 5 = excellent)")
        colonnes = st.columns(3)
        for i, (cle, nom) in enumerate(SERVICES.items()):
            profil[cle] = colonnes[i % 3].slider(nom, 0, 5, 3)
        reel = st.radio("Au final, êtes-vous satisfait de ce vol ?", ["Oui", "Non"],
                        index=None, horizontal=True)
    valider = st.form_submit_button("Valider mon avis")

with onglet1:
    if valider and (not prenom.strip() or not nom_passager.strip() or not numero.strip() or depart == arrivee or reel is None):
        st.session_state.pop("ligne", None)
        st.error("Indiquez votre prénom, votre nom, le numéro de vol, deux villes différentes et si vous êtes satisfait.")
    # Prédiction puis enregistrement de l’avis
    elif valider:
        if depart in GPS and arrivee in GPS:
            profil["Flight Distance"] = distance_miles(depart, arrivee)
        ligne = pd.DataFrame([profil])[list(m["modele"].feature_names_in_)]
        p = float(m["modele"].predict_proba(ligne)[0, 1])
        avis = {"Prénom": prenom.strip(), "Nom": nom_passager.strip(), "Vol": numero.strip().upper(), "Avion": avion, "Départ": depart,
                "Arrivée": arrivee, **profil, "Réel": int(reel == "Oui"), "Probabilité": p}
        pd.concat([lire_avis(), pd.DataFrame([avis])]).to_csv(FICHIER, index=False)
        st.session_state["ligne"] = (ligne, p, profil["Flight Distance"])
        st.balloons()

    if "ligne" in st.session_state:
        ligne, p, miles = st.session_state["ligne"]
        with st.container(border=True):
            st.subheader("Merci pour votre avis !")
            x, y = st.columns(2)
            x.metric("Probabilité de satisfaction", f"{p:.0%}")
            y.metric("Distance", f"{miles} miles", f"{round(miles * 1.609)} km", delta_color="off")
            st.progress(p)
            gains = {}
            for cle, nom in SERVICES.items():
                if 0 < ligne[cle].iloc[0] < 5:
                    essai = ligne.copy()
                    essai[cle] = 5
                    gains[nom] = m["modele"].predict_proba(essai)[0, 1] - p
            for nom, gain in sorted(gains.items(), key=lambda t: -t[1])[:3]:
                if gain > 0.005:
                    st.write(f"À améliorer : **{nom}** ({gain * 100:+.0f} points si noté 5)")

# Compteurs en haut de page
tous = lire_avis()
x, y = compteurs.columns(2)
x.metric("Personnes ayant donné leur avis", len(tous))
y.metric("Passagers satisfaits (déclarés)", f"{tous['Réel'].mean():.0%}" if len(tous) else "–")


def avis_de(choix):
    return tous[tous["Avion"] == choix] if len(tous) else tous


# Onglet Explorer : avis par avion et données d’entraînement
with onglet2:
    choix = st.selectbox("Choisissez un avion", AVIONS, key="avion_explorer")
    sous = avis_de(choix)
    if len(sous):
        x, y, z = st.columns(3)
        x.metric("Avis", len(sous))
        y.metric("Satisfaits", f"{sous['Réel'].mean():.0%}")
        z.metric("Vols différents", sous["Vol"].nunique())
        st.subheader("Note moyenne par service")
        st.bar_chart(sous[list(SERVICES)].replace(0, float("nan")).mean().rename(index=SERVICES),
                     horizontal=True)
        st.dataframe(sous[["Vol", "Départ", "Arrivée", "Class"]], hide_index=True)
    else:
        st.info("Pas encore d’avis pour cet avion.")
    with st.expander("Données d’entraînement (tous avions confondus)"):
        satisfait = df["satisfaction"].eq("satisfied")
        st.metric("Passagers satisfaits", f"{satisfait.mean():.1%}")
        st.bar_chart(satisfait.groupby(df["Class"]).mean())

# Onglet Performance : avis par avion et scores généraux
with onglet3:
    choix = st.selectbox("Choisissez un avion", AVIONS, key="avion_perf")
    sous = avis_de(choix)
    noms = ["Insatisfait", "Satisfait"]
    if len(sous):
        predit = (sous["Probabilité"] >= 0.5).astype(int)
        st.metric(f"Prédictions correctes sur les avis {choix}",
                  f"{(predit == sous['Réel']).mean():.0%}", f"{len(sous)} avis", delta_color="off")
        table = pd.crosstab(sous["Réel"], predit).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
        table.index = [f"Réel : {n}" for n in noms]
        table.columns = [f"Prédit : {n}" for n in noms]
        st.table(table)
        if len(sous) < 30:
            st.caption("Moins de 30 avis : ce pourcentage n’est pas encore fiable.")
    else:
        st.info("Pas encore d’avis pour cet avion.")
    with st.expander("Performance générale du modèle (test Kaggle)", expanded=True):
        st.write(f"Modèle retenu : **{m['nom']}**")
        for col, (nom, val) in zip(st.columns(3), m["test"].items()):
            col.metric(nom, f"{val:.3f}")
        st.dataframe(pd.DataFrame(m["validation"]).T.style.format("{:.3f}"))
        st.table(pd.DataFrame(m["matrice"], index=[f"Réel : {n}" for n in noms],
                              columns=[f"Prédit : {n}" for n in noms]))
        st.bar_chart(m["importance"].head(10).rename(index=lambda c: SERVICES.get(c, c)),
                     horizontal=True)

st.markdown('<div class="pied">SkyAvis, votre avis prend de l’altitude. Marque fictive, projet scolaire.</div>',
            unsafe_allow_html=True)
