import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN

# =========================
# PARAMETRI
# =========================

# distanza massima per considerare due fermate uguali
# (es. fermate in direzioni opposte sulla stessa strada)
DISTANZA_METRI = 50

# =========================
# CARICAMENTO FILE
# =========================

nodes = pd.read_csv("data/processed/nodi_gephi.csv")
edges = pd.read_csv("data/processed/archi_gephi.csv")

print(f"Nodi iniziali: {len(nodes)}")
print(f"Archi iniziali: {len(edges)}")

# =========================
# PREPARAZIONE COORDINATE
# =========================

coords = np.radians(
    nodes[['latitude', 'longitude']].values
)

# Conversione metri -> radianti
kms_per_radian = 6371.0088
epsilon = (DISTANZA_METRI / 1000) / kms_per_radian

# =========================
# CLUSTERING GEOGRAFICO
# =========================

db = DBSCAN(
    eps=epsilon,
    min_samples=1,
    algorithm='ball_tree',
    metric='haversine'
)

clusters = db.fit_predict(coords)

nodes['cluster'] = clusters

# =========================
# CREAZIONE NUOVI NODI
# =========================

# ID nuovo nodo = cluster
nodes['new_id'] = nodes['cluster']

# Nodo rappresentativo:
# prende il nome più frequente nel cluster
nodes_clean = (
    nodes
    .groupby('new_id')
    .agg({
        'latitude': 'mean',
        'longitude': 'mean',
        'Label': lambda x: x.mode().iloc[0]
    })
    .reset_index()
)

nodes_clean = nodes_clean.rename(columns={
    'new_id': 'Id'
})

# =========================
# MAPPING VECCHI -> NUOVI ID
# =========================

mapping = nodes[['Id', 'new_id']]

# Convertiamo in stringa per sicurezza
mapping['Id'] = mapping['Id'].astype(str)
mapping['new_id'] = mapping['new_id'].astype(str)

edges['Source'] = edges['Source'].astype(str)
edges['Target'] = edges['Target'].astype(str)

# =========================
# AGGIORNAMENTO ARCHI
# =========================

# SOURCE
edges = edges.merge(
    mapping,
    left_on='Source',
    right_on='Id',
    how='left'
)

edges = edges.rename(columns={
    'new_id': 'Source_new'
})

edges = edges.drop(columns=['Id'])

# TARGET
edges = edges.merge(
    mapping,
    left_on='Target',
    right_on='Id',
    how='left'
)

edges = edges.rename(columns={
    'new_id': 'Target_new'
})

edges = edges.drop(columns=['Id'])

# =========================
# CREAZIONE ARCHI PULITI
# =========================

edges_clean = edges[[
    'Source_new',
    'Target_new',
    'Weight'
]].copy()

edges_clean = edges_clean.rename(columns={
    'Source_new': 'Source',
    'Target_new': 'Target'
})

# =========================
# RIMOZIONE SELF-LOOPS
# =========================

edges_clean = edges_clean[
    edges_clean['Source'] != edges_clean['Target']
]

# =========================
# AGGREGAZIONE ARCHI DUPLICATI
# =========================

edges_clean = (
    edges_clean
    .groupby(['Source', 'Target'], as_index=False)
    .agg({
        'Weight': 'sum'
    })
)

# =========================
# STATISTICHE FINALI
# =========================

print("\n--- RISULTATO ---")
print(f"Nodi finali: {len(nodes_clean)}")
print(f"Archi finali: {len(edges_clean)}")

# =========================
# ESPORTAZIONE
# =========================

nodes_clean.to_csv(
    "data/processed/nodi_gephi_clean.csv",
    index=False
)

edges_clean.to_csv(
    "data/processed/archi_gephi_clean.csv",
    index=False
)

print("\nFile esportati:")
print("- nodi_gephi_clean.csv")
print("- archi_gephi_clean.csv")