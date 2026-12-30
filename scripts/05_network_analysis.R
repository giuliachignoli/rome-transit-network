library(igraph)
library(igraphdata)

nodi <- read.csv("data/processed/nodi_gephi_clean.csv")
archi <- read.csv("data/processed/archi_gephi_clean.csv")
grafo <- graph_from_data_frame(d = archi, vertices = nodi, directed = FALSE)

print(grafo)
summary(grafo)

plot(grafo)

#Diametro e cammino medio

diametro_mezzi <- diameter(grafo)
diametro_mezzi
cammino_medio <- mean_distance(grafo)
cammino_medio

#Coefficiente di Clustering

transitivity(grafo, type="global")
transitivity(grafo, type="average")

#Grado dei nodi

gradi_nodi <- degree(grafo)
gradi_nodi
grado_max <- gradi_nodi[which.max(degree(grafo))]
grado_max
grado_min <- gradi_nodi[which.min(degree(grafo))]
grado_min
grado_medio <- mean(gradi_nodi)
grado_medio

#Istogramma sulla distribuzione del grado di nodi

table(gradi_nodi)
hist(gradi_nodi, main="Distribuzione del grado dei nodi",
     col="blue", prob=T,
     breaks=c(1, 2, 3, 5, 10, 40), xlab="Grado dei nodi",
     ylab="Densità", xaxt="n")
axis(side=1, at=c(1, 2, 3, 5, 10, 40))

sum(gradi_nodi>=10)/length(gradi_nodi)

#Assortatività

assortativity_degree(grafo, directed=F)

#Correlazione grado-vicini

knn <- knn(grafo)
knn
plot(gradi_nodi, knn$knn,
     xlab="Grado del nodo",
     ylab="Grado medio dei vicini",
     main="Correlazione di Grado (KNN)",
     pch=16, cex=0.9,
     col = rgb(0.2, 0.2, 0.2, alpha=0.25))

#Cliques Massimali

cliques_piu_grandi <- largest_cliques(grafo)
fermate_clique_max <- V(grafo)$Label[cliques_piu_grandi[[1]]]
print(fermate_clique_max)

#Comunità

com_infomap <- cluster_infomap(grafo)

length(sizes(com_infomap))
head(sort(sizes(com_infomap), decreasing = TRUE), 10)

V(grafo)$community <- membership(com_infomap)
fermate_com_1 <- V(grafo)$Label[V(grafo)$community == 1]
head(fermate_com_1, 20)

nodi_com_1 <- which(V(grafo)$community == 1)
subgrafo_termini <- induced_subgraph(grafo, nodi_com_1)
plot(subgrafo_termini, 
     main = "Comunità Termini/Rione Esquilino",
     vertex.color = "orange",               
     vertex.size = 12,                     
     vertex.label = V(subgrafo_termini)$Label, 
     vertex.label.color = "black",          
     vertex.label.cex = 0.55,               
     vertex.label.dist = 1.2,               
     edge.color = "gray",                 
     edge.width = 1.5)



#Hub Locali (Degree Centrality)

hub_grado <- data.frame(
  Stazione = V(grafo)$Label,
  Grado = degree(grafo)
)
head(hub_grado[order(-hub_grado$Grado), ], 10)

#Hub connettori (Betweenness Centrality)

hub_betweenness <- data.frame(
  Stazione = V(grafo)$Label,
  Betweenness = betweenness(grafo, directed = FALSE)
)
head(hub_betweenness[order(-hub_betweenness$Betweenness), ], 10)

#Hub Autorevoli (PageRank)

hub_pagerank <- data.frame(
  Stazione = V(grafo)$Label,
  PageRank = page_rank(grafo)$vector
)
head(hub_pagerank[order(-hub_pagerank$PageRank), ], 10)

# CONFRONTO CON MODELLI TEORICI

# 1. Rete Reale
c_reale <- transitivity(grafo, type="global")
l_reale <- mean_distance(grafo)
eff_glob_reale <- global_efficiency(grafo, directed = FALSE)
eff_loc_reale  <- mean(local_efficiency(grafo, directed = FALSE))

# 2. Rete random
n_nodi <- vcount(grafo)
n_archi <- ecount(grafo)

set.seed(123)
er_net <- sample_gnm(n = n_nodi, m = n_archi)
c_er <- transitivity(er_net, type="global")
l_er <- mean_distance(er_net)
eff_glob_er <- global_efficiency(er_net, directed = FALSE)
eff_loc_er  <- mean(local_efficiency(er_net, directed = FALSE))

# 3. Rete Small-World
grado_medio <- mean(degree(grafo))

set.seed(123)
sw_net <- sample_smallworld(dim = 1, size = n_nodi, nei = max(1, round(grado_medio/2)), p = 0.2)
c_sw <- transitivity(sw_net, type="global")
l_sw <- mean_distance(sw_net)
eff_glob_sw <- global_efficiency(sw_net, directed = FALSE)
eff_loc_sw  <- mean(local_efficiency(sw_net, directed = FALSE))

# 4. Tabella di confronto finale
tabella_confronto <- data.frame(
  Modello = c("Rete Roma", "Rete Random", "Rete Small-World (p=0.2)"),
  Clustering = c(c_reale, c_er, c_sw),
  Cammino_Medio = c(l_reale, l_er, l_sw),
  Eff_Globale = c(eff_glob_reale, eff_glob_er, eff_glob_sw),
  Eff_Locale = c(eff_loc_reale, eff_loc_er, eff_loc_sw)
)

print(tabella_confronto)

#ANALISI DI ROBUSTEZZA (Guasto casuale)

set.seed(123)

nodi_da_rimuovere_random <- sample(V(grafo)$Label, 50)

dimensioni_componente_random <- c()

comp_iniziale <- components(grafo)
dimensioni_componente_random <- c(dimensioni_componente_random, max(comp_iniziale$csize))

grafo_random <- grafo
for(nodo in nodi_da_rimuovere_random) {
  grafo_random <- delete_vertices(grafo_random, which(V(grafo_random)$Label == nodo))
  comp <- components(grafo_random)
  dimensioni_componente_random <- c(dimensioni_componente_random, max(comp$csize))
}

#ANALISI DI ROBUSTEZZA(Attacco Mirato)

nodi_da_rimuovere_mirato <- head(hub_betweenness[order(-hub_betweenness$Betweenness), "Stazione"], 50)

dimensioni_componente_mirato <- c()

comp_iniziale <- components(grafo)
dimensioni_componente_mirato <- c(dimensioni_componente_mirato, max(comp_iniziale$csize))

grafo_mirato <- grafo
for(nodo in nodi_da_rimuovere_mirato) {
  grafo_mirato <- delete_vertices(grafo_mirato, which(V(grafo_mirato)$Label == nodo))
  comp <- components(grafo_mirato)
  dimensioni_componente_mirato <- c(dimensioni_componente_mirato, max(comp$csize))
}

# Grafico di confronto

ymin <- min(c(dimensioni_componente_mirato, dimensioni_componente_random))
ymax <- max(c(dimensioni_componente_mirato, dimensioni_componente_random))

plot(0:50, dimensioni_componente_mirato, type="b", col="red", pch=19, ylim=c(ymin, ymax),
     xlab="Numero di nodi rimossi",
     ylab="Dimensione della Giant Component",
     main="Analisi di robustezza della rete di Roma")

lines(0:50, dimensioni_componente_random, type="b", col="blue", pch=18)

legend("bottomleft", legend=c("Attacco mirato (Betweenness)", "Guasto casuale (Random)"),
       col=c("red", "blue"), pch=c(19, 18), lty=1, bty="n")



