# Rome Public Transport as a Network

Network analysis of Rome's public transport system, built from the official GTFS feed.
Individual project for the **Network Analytics** course (B.Sc. in Statistics for Management, Sapienza University of Rome, 2025/26).

**Tools:** Python (pandas, scikit-learn, NetworkX, GeoPandas) · R (igraph) · Gephi · QGIS

![Stops of the network on the map of Rome](figures/qgis_map.png)
*Stops of the network drawn on the map of Rome in QGIS (basemap © OpenStreetMap contributors).*

## Questions

- Which stops really hold the network together: the ones with many connections, or the ones that act as bridges between different parts of the city?
- How does the real network compare with a random (Erdős–Rényi) and a small-world (Watts–Strogatz) network of the same size?
- What happens if stops are closed, at random (failures, strikes) or deliberately (the most central ones)?

## Data and network construction

- **Source:** static GTFS feed of [Roma Servizi per la Mobilità](https://romamobilita.it) (April 2026), covering Atac, Troiani, SAP, BIS and Tuscia.
- **Nodes** are stops. **Edges** (undirected) link two stops that are consecutive on at least one scheduled trip (`stop_times.txt`). The edge weight is the number of trips that use the link.
- Stops on opposite sides of the same street have different IDs in GTFS. They were merged with **DBSCAN on haversine distance** (radius 50 m), so 8,364 raw stops became **6,207 nodes**, connected by **9,444 edges**.

## Main results

| | Rome | Random | Small-world (p = 0.2) |
|---|---|---|---|
| Global clustering | 0.12 | 0.0004 | 0.12 |
| Average shortest path | 21.1 | 7.2 | 7.6 |
| Global efficiency | 0.059 | 0.133 | 0.138 |
| Local efficiency | 0.299 | 0.114 | 0.293 |

- **Hubs are not where you expect.** Termini has by far the highest degree, but the highest **betweenness** belongs to *Cimitero Flaminio / V.le Uffici*. It is the only gateway between the dense cluster of stops inside the Flaminio cemetery and the rest of the city.
- **Local, not global, efficiency.** The network is as clustered as a small-world network and has even higher local efficiency, but its average path is about three times longer: geography and costs make random "shortcuts" impossible.
- Further results: degree assortativity of 0.22, 909 Infomap communities (the largest around Termini and Esquilino), and a largest clique of size 4.
- **Robustness:** removing the 50 stops with the highest betweenness shrinks the giant component by fewer than 100 stops. With random failures, the giant component suddenly loses about 140 stops between the 21st and the 23rd removal. This is the opposite of the usual scale-free behaviour, and the cause is peripheral branches that depend on a single line.

![Robustness analysis](figures/robustness.png)

<details>
<summary>More figures</summary>

Network layout in Gephi (node size = degree, colour = clustering coefficient):

![Gephi layout](figures/gephi_layout.png)

The Flaminio cemetery cluster and its gateway stop:

![Flaminio cemetery](figures/flaminio_cemetery.png)

</details>

## Repository structure

```
scripts/
  01_gtfs_to_edges.py      # GTFS -> raw node and edge lists
  02_merge_stops.py        # merges stops within 50 m (DBSCAN, haversine)
  03_compute_metrics.py    # degree and betweenness with NetworkX
  04_edges_to_geojson.py   # edges as lines for QGIS
  05_network_analysis.R    # full analysis in igraph
data/processed/            # cleaned nodes and edges, node metrics, GeoJSON
gephi/                     # Gephi project
figures/
report/                    # full report (in Italian)
```

## How to reproduce

1. Download the GTFS feed from Roma Servizi per la Mobilità and unzip it into `data/raw/`. The raw files are not included because of their size: `stop_times.txt` alone is over 200 MB.
2. From the repository root, run the scripts in order:
   ```
   python scripts/01_gtfs_to_edges.py
   python scripts/02_merge_stops.py
   python scripts/03_compute_metrics.py
   python scripts/04_edges_to_geojson.py
   Rscript scripts/05_network_analysis.R
   ```
   To skip the GTFS step, the cleaned files in `data/processed/` can be used directly for steps 3–5.

The GTFS feed changes over time, so a newer download will give slightly different numbers. Code comments are in Italian.

## Report

The full report (16 pages, in Italian) is in [`report/Report_Trasporto_Roma.pdf`](report/Report_Trasporto_Roma.pdf).

Data: Roma Servizi per la Mobilità open data, released under a Creative Commons Attribution licence.
