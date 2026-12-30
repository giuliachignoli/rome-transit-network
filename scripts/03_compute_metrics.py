import pandas as pd
import networkx as nx

nodes = pd.read_csv("data/processed/nodi_gephi_clean.csv")
edges = pd.read_csv("data/processed/archi_gephi_clean.csv")

print(f"Nodi: {len(nodes)}")
print(f"Archi: {len(edges)}")

# =========================
# CREA GRAFO
# =========================

G = nx.Graph()

# aggiunge nodi
for _, row in nodes.iterrows():

    G.add_node(
        str(row['Id']),
        label=row['Label'],
        latitude=row['latitude'],
        longitude=row['longitude']
    )

# aggiunge archi
for _, row in edges.iterrows():

    source = str(row['Source'])
    target = str(row['Target'])

    if source != target:
        G.add_edge(source, target)

print("Grafo creato")

# =========================
# CALCOLO DEGREE
# =========================

print("Calcolo degree...")

degree_dict = dict(G.degree())

# =========================
# CALCOLO BETWEENNESS
# =========================

print("Calcolo betweenness...")
print("Potrebbe richiedere alcuni minuti...")

betweenness_dict = nx.betweenness_centrality(
    G,
    normalized=True
)

# =========================
# AGGIUNTA COLONNE
# =========================

nodes['Degree'] = nodes['Id'].astype(str).map(degree_dict)

nodes['Betweenness'] = (
    nodes['Id']
    .astype(str)
    .map(betweenness_dict)
)

# =========================
# ESPORTAZIONE
# =========================

output_file = "data/processed/nodi_metriche.csv"

nodes.to_csv(output_file, index=False)

print("\nFile creato:")
print(output_file)