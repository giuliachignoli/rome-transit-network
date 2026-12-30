import pandas as pd

def process_gtfs_for_gephi():
    print("Inizio elaborazione dati GTFS per Roma...")

    # --- 1. CREAZIONE TABELLA NODI (stops.txt) ---
    print("Caricamento stops.txt...")
    # Leggiamo solo le colonne che ci servono per risparmiare memoria
    nodes = pd.read_csv('data/raw/stops.txt', usecols=['stop_id', 'stop_name', 'stop_lat', 'stop_lon'])
    
    # Gephi vuole 'Id' e 'Label'
    nodes.rename(columns={
        'stop_id': 'Id',
        'stop_name': 'Label',
        'stop_lat': 'latitude',
        'stop_lon': 'longitude'
    }, inplace=True)
    
    nodes.to_csv('data/processed/nodi_gephi.csv', index=False)
    print(f"Salvati {len(nodes)} nodi in 'data/processed/nodi_gephi.csv'")

    # --- 2. CREAZIONE TABELLA ARCHI (stop_times.txt) ---
    print("Caricamento stop_times.txt (operazione lenta, attendere)...")
    # Leggiamo solo le colonne essenziali
    edges_raw = pd.read_csv('data/raw/stop_times.txt', usecols=['trip_id', 'stop_id', 'stop_sequence'])
    
    # Ordiniamo per corsa e sequenza temporale
    print("Ordinamento sequenze...")
    edges_raw.sort_values(by=['trip_id', 'stop_sequence'], inplace=True)

    # Creiamo la colonna 'Target' spostando in alto la fermata successiva per ogni trip
    print("Calcolo collegamenti tra fermate...")
    edges_raw['Source'] = edges_raw['stop_id']
    edges_raw['Target'] = edges_raw.groupby('trip_id')['stop_id'].shift(-1)

    # Rimuoviamo le righe che non hanno una destinazione (l'ultima fermata di ogni corsa)
    edges = edges_raw.dropna(subset=['Target'])

    # --- 3. AGGREGAZIONE E PESO (Weight) ---
    # Molte linee fanno lo stesso percorso. Contiamo quante volte appare un arco
    # per definire il "Weight" (importanza del collegamento)
    print("Aggregazione archi e calcolo pesi...")
    edges_final = edges.groupby(['Source', 'Target']).size().reset_index(name='Weight')

    # Gephi preferisce che le colonne siano stringhe/interi puliti
    edges_final.to_csv('data/processed/archi_gephi.csv', index=False)
    print(f"Salvati {len(edges_final)} archi unici in 'data/processed/archi_gephi.csv'")
    print("\nProcesso completato! Ora puoi importare i due file in Gephi.")

if __name__ == "__main__":
    process_gtfs_for_gephi()