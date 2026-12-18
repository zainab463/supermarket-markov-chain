"""
Prédiction du comportement des clients dans un supermarché
Chaînes de Markov à temps discret - Modélisation Probabiliste

Lancer avec :  streamlit run app.py
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx
import streamlit as st

st.set_page_config(page_title="Supermarché - Markov", layout="wide")
st.title("🛒 Prédiction du comportement des clients")
st.caption("Chaîne de Markov à temps discret")

# ------------------------------------------------------------------
# Les rayons du supermarché (début = Entrée, fin = Caisse)
# ------------------------------------------------------------------
DEBUT = "Entrée"
FIN = "Caisse"
RAYONS_PAR_DEFAUT = {
    "Fruits": "🍎", "Légumes": "🥕", "Boulangerie": "🥖", "Boucherie": "🥩",
    "Laitier": "🧀", "Boissons": "🥤", "Épicerie": "🥫", "Hygiène": "🧴",
}

# Mémoire de l'application (garde les données entre les clics)
if "icones" not in st.session_state:
    st.session_state.icones = dict(RAYONS_PAR_DEFAUT)
if "parcours" not in st.session_state:
    st.session_state.parcours = []          # liste de tous les clients enregistrés
if "client" not in st.session_state:
    st.session_state.client = [DEBUT]       # parcours du client en cours

icones = st.session_state.icones
rayons = [DEBUT] + list(icones.keys()) + [FIN]

# Ajouter un rayon (optionnel, dans la barre latérale)
with st.sidebar:
    st.header("⚙️ Rayons")
    nouveau = st.text_input("Ajouter un rayon")
    if st.button("Ajouter") and nouveau.strip() and nouveau.strip() not in rayons:
        icones[nouveau.strip()] = "🏷️"
        st.rerun()
    st.divider()
    nb_exemple = st.number_input("Nombre de clients pour l'exemple",
                                 min_value=1, max_value=1000, value=6)
    if st.button("🎲 Charger un exemple"):
        rng = np.random.default_rng()
        milieu = list(icones.keys())
        for _ in range(int(nb_exemple)):
            chemin = [DEBUT]
            for r in rng.choice(milieu, size=rng.integers(1, 5), replace=False):
                chemin.append(str(r))
            chemin.append(FIN)
            st.session_state.parcours.append(chemin)
        st.rerun()
    if st.button("🗑️ Effacer tous les clients"):
        st.session_state.parcours = []
        st.session_state.client = [DEBUT]
        st.rerun()

# ------------------------------------------------------------------
# 1. Enregistrer un client en cliquant sur les carrés
# ------------------------------------------------------------------
st.header("1. Enregistrer le parcours d'un client")
st.write("Clique sur les rayons **dans l'ordre** où le client les visite. "
         "Clique sur **💳 Caisse** pour terminer et passer au client suivant.")

# Grille de carrés (4 par ligne)
noms = list(icones.keys())
for debut in range(0, len(noms), 4):
    cols = st.columns(4)
    for col, nom in zip(cols, noms[debut:debut + 4]):
        if col.button(f"{icones[nom]}\n\n{nom}", key="btn_" + nom,
                      width="stretch"):
            if st.session_state.client[-1] != nom:   # pas deux fois de suite
                st.session_state.client.append(nom)
            st.rerun()

c1, c2 = st.columns([3, 1])
if c1.button("💳  Caisse  (terminer ce client)", type="primary",
             width="stretch"):
    st.session_state.client.append(FIN)
    st.session_state.parcours.append(st.session_state.client)
    st.session_state.client = [DEBUT]
    st.rerun()
if c2.button("↩️ Annuler dernier", width="stretch"):
    if len(st.session_state.client) > 1:
        st.session_state.client.pop()
    st.rerun()

st.info("Client en cours :  " + "  →  ".join(st.session_state.client))
st.write(f"**Clients enregistrés : {len(st.session_state.parcours)}**")
with st.expander("Voir les parcours enregistrés"):
    for i, p in enumerate(st.session_state.parcours, 1):
        st.write(f"{i}. " + " → ".join(p))

if not st.session_state.parcours:
    st.warning("Enregistre au moins un client (ou charge l'exemple dans la barre latérale).")
    st.stop()

# ------------------------------------------------------------------
# Comptage automatique des passages  i -> j
# ------------------------------------------------------------------
comptes = pd.DataFrame(0, index=rayons, columns=rayons, dtype=float)
for p in st.session_state.parcours:
    for a, b in zip(p[:-1], p[1:]):
        if a in rayons and b in rayons:
            comptes.loc[a, b] += 1

# Matrice de transition : P[i][j] = nombre(i -> j) / total de la ligne i
totaux = comptes.sum(axis=1)
P = comptes.div(totaux.replace(0, np.nan), axis=0).fillna(0)
P.loc[FIN, FIN] = 1.0                       # Caisse = état absorbant (fin)
utilises = [r for r in rayons if totaux[r] > 0 or comptes[r].sum() > 0]
P_aff = P.loc[utilises, utilises]

st.header("2. Le modèle calculé")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Nombre de passages")
    st.dataframe(comptes.loc[utilises, utilises].astype(int))
    st.subheader("Matrice de transition P")
    st.dataframe(P_aff.style.format("{:.2f}").background_gradient(cmap="Blues"))

with col2:
    st.subheader("Graphe de la chaîne")
    G = nx.DiGraph()
    G.add_nodes_from(utilises)
    for i in utilises:
        for j in utilises:
            if P.loc[i, j] > 0 and i != j:
                G.add_edge(i, j, weight=round(P.loc[i, j], 2))

    fig, ax = plt.subplots(figsize=(7, 6))
    pos = nx.circular_layout(G)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color="#9FE1CB", node_size=2000)
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=9)

    # Une couleur différente pour chaque flèche ; son chiffre a la même couleur
    couleurs = plt.cm.tab10.colors
    style = "arc3,rad=0.15"
    for k, (i, j, d) in enumerate(G.edges(data=True)):
        c = couleurs[k % len(couleurs)]
        nx.draw_networkx_edges(G, pos, ax=ax, edgelist=[(i, j)], edge_color=[c],
                               width=1 + 2 * d["weight"], arrowsize=18,
                               connectionstyle=style, node_size=2000)
        nx.draw_networkx_edge_labels(G, pos, ax=ax, edge_labels={(i, j): d["weight"]},
                                     font_color=c, font_size=9, font_weight="bold",
                                     connectionstyle=style, label_pos=0.35,
                                     bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.axis("off")
    st.pyplot(fig)
    st.caption("Chaque flèche a sa couleur ; le chiffre de la même couleur est sa probabilité.")

# ------------------------------------------------------------------
# 3. Prédiction
# ------------------------------------------------------------------
st.header("3. Prédiction")
departs = [r for r in utilises if r != FIN]
c1, c2 = st.columns(2)
actuel = c1.selectbox("Rayon actuel du client", departs)
n = c2.number_input("Nombre d'étapes à prévoir", min_value=1, max_value=20, value=1)

pi0 = np.zeros(len(utilises))
pi0[utilises.index(actuel)] = 1.0
pi_n = pi0 @ np.linalg.matrix_power(P_aff.values, int(n))   # pi_n = pi0 · P^n

ligne = P.loc[actuel]
maxi = ligne.max()
gagnants = ligne[ligne == maxi].index.tolist()   # tous les rayons à égalité
if len(gagnants) == 1:
    st.success(f"Prochain rayon le plus probable : **{gagnants[0]}** ({maxi:.0%})")
else:
    st.success(f"Égalité : **{' ou '.join(gagnants)}** ({maxi:.0%} chacun)")
st.write(f"Où sera le client dans **{n}** étape(s) :")
st.bar_chart(pd.Series(pi_n, index=utilises))

# ------------------------------------------------------------------
# 4. Rayons les plus fréquentés à long terme (distribution stationnaire)
# ------------------------------------------------------------------
st.header("4. Rayons les plus fréquentés")
st.write("Si le magasin tourne longtemps (un client paye, un nouveau client entre), "
         "quel pourcentage des passages se fait dans chaque rayon ?")

# On boucle la chaîne : après la Caisse, un nouveau client arrive à l'Entrée
P_boucle = P_aff.copy()
P_boucle.loc[FIN] = 0.0
P_boucle.loc[FIN, DEBUT] = 1.0

# On résout  πP = π  avec  Σπ = 1
k = len(utilises)
A = np.vstack([P_boucle.values.T - np.eye(k), np.ones(k)])
b_vec = np.zeros(k + 1)
b_vec[-1] = 1.0
pi = np.linalg.lstsq(A, b_vec, rcond=None)[0]
pi = pd.Series(np.clip(pi, 0, None), index=utilises)

# On garde seulement les rayons (sans Entrée ni Caisse), en pourcentage
pi = pi.drop([DEBUT, FIN])
pi = (pi / pi.sum() * 100).sort_values(ascending=False)

st.bar_chart(pi)
st.success(f"🏆 Rayon le plus fréquenté : **{pi.index[0]}** "
           f"({pi.iloc[0]:.0f} % des passages)")
with st.expander("📐 Voir la formule"):
    st.latex(r"\pi P = \pi \qquad \sum_i \pi_i = 1")
    st.write("π est la **distribution stationnaire** : la part de chaque rayon "
             "quand le magasin fonctionne longtemps.")