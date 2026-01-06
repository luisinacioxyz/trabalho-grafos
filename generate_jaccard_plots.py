"""
Visualizacao Avancada: A* no Espaco de Estrategias (Jaccard)
Classificacao baseada na distribuicao real do Polymarket.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from collections import defaultdict
import networkx as nx

from data.wallet_graph import (
    generate_simulated_wallets, 
    build_wallet_correlation_graph, 
    a_star_wallet_graph, 
    dijkstra_wallet_graph,
    extract_investment_recommendations
)

os.makedirs('latex/figures', exist_ok=True)

print("=" * 60)
print("VISUALIZACAO: EVOLUCAO ESTRATEGICA (6 CATEGORIAS)")
print("=" * 60)

# 1. Gerar Whales
wallets = generate_simulated_wallets(60)
graph_dict, wallet_info = build_wallet_correlation_graph(wallets)

# Converter para NetworkX para layout
G = nx.Graph()
for u, neighbors in graph_dict.items():
    for v, w in neighbors:
        G.add_edge(u, v, weight=w)

# Filtrar componentes desconexos (ficar com o maior)
if len(G) > 0:
    largest_cc = max(nx.connected_components(G), key=len)
    G = G.subgraph(largest_cc).copy()

print(f"Grafo (Maior Componente): {G.number_of_nodes()} nos, {G.number_of_edges()} arestas")

# Contar perfis
profile_counts = defaultdict(int)
for addr in G.nodes():
    profile_counts[wallet_info[addr]['profile']] += 1
print(f"Distribuicao de Perfis: {dict(profile_counts)}")

# Selecionar Origem (TECH) e Destino (DIVERSIFIED)
tech_wallets = [w['address'] for w in wallets if w['profile'] == 'TECH' and w['address'] in G]
div_wallets = [w['address'] for w in wallets if w['profile'] == 'DIVERSIFIED' and w['address'] in G]

if not tech_wallets:
    # Fallback: usar qualquer especialista
    tech_wallets = [w['address'] for w in wallets if w['profile'] != 'DIVERSIFIED' and w['address'] in G]

if not div_wallets:
    # Fallback: usar o de maior PnL que nao seja tech
    div_wallets = [w['address'] for w in wallets if w['address'] in G]

source = min(tech_wallets, key=lambda addr: wallet_info[addr]['pnl'])
target = max(div_wallets, key=lambda addr: wallet_info[addr]['pnl'])

print(f"Source ({wallet_info[source]['profile']}) -> Target ({wallet_info[target]['profile']})")

# Executar A*
path_astar, _, stats_astar = a_star_wallet_graph(graph_dict, wallet_info, source, target)
path_dij, _, stats_dij = dijkstra_wallet_graph(graph_dict, source, target)

reduction = (1 - stats_astar['nodes_visited'] / stats_dij['nodes_visited']) * 100 if stats_dij['nodes_visited'] > 0 else 0
print(f"A* visitou {stats_astar['nodes_visited']} nos (Reducao: {reduction:.1f}%)")


# ===== PLOT 1: STRATEGY MANIFOLD =====
pos = nx.spring_layout(G, weight='weight', k=0.5, seed=42)

fig, ax = plt.subplots(figsize=(14, 10))

# Cores por categoria (correspondendo ao pie chart)
profile_colors = {
    'CRYPTO': '#FF9800',      # Laranja (como no pie chart)
    'POLITICS': '#3F51B5',    # Azul
    'SPORTS': '#4CAF50',      # Verde
    'ECONOMICS': '#9C27B0',   # Roxo
    'TECH': '#F44336',        # Vermelho
    'DIVERSIFIED': '#9E9E9E'  # Cinza (Other)
}

# Desenhar arestas
nx.draw_networkx_edges(G, pos, alpha=0.1, edge_color='#999999')

# Desenhar nos por perfil
for profile, color in profile_colors.items():
    nodes = [n for n in G.nodes() if wallet_info[n]['profile'] == profile]
    if nodes:
        nx.draw_networkx_nodes(G, pos, nodelist=nodes, node_color=color, 
                               node_size=120, label=profile, alpha=0.9)

# Desenhar caminho A*
if path_astar:
    path_edges = list(zip(path_astar, path_astar[1:]))
    nx.draw_networkx_nodes(G, pos, nodelist=path_astar, node_color='gold', 
                           node_size=280, edgecolors='black', linewidths=2)
    nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='gold', 
                           width=3, alpha=0.9)

# Labels
labels = {source: "START", target: "GOAL"}
nx.draw_networkx_labels(G, pos, labels=labels, font_size=10, font_weight='bold')

plt.title("Strategy Manifold: Navegação entre Perfis de Investimento\n(Classificação: Crypto, Politics, Sports, Economics, Tech, Diversified)", 
          fontsize=14, fontweight='bold')
plt.legend(scatterpoints=1, loc='upper left')
plt.axis('off')

plt.tight_layout()
plt.savefig('latex/figures/jaccard_manifold.png', dpi=150, bbox_inches='tight')
plt.close()
print("Salvo: jaccard_manifold.png")


# ===== PLOT 2: EVOLUCAO PASSO A PASSO =====
if path_astar:
    n_steps = len(path_astar)
    fig, axes = plt.subplots(n_steps, 1, figsize=(12, 2.5 * n_steps))
    if n_steps == 1: axes = [axes]

    for i, ax in enumerate(axes):
        addr = path_astar[i]
        info = wallet_info[addr]
        
        color = profile_colors.get(info['profile'], '#CCCCCC')
        ax.set_facecolor(color + '20')
        
        title = f"PASSO {i}: {info['profile']}"
        ax.text(0.02, 0.7, title, fontsize=12, fontweight='bold', transform=ax.transAxes)
        ax.text(0.02, 0.4, f"PnL: ${info['pnl']:,} | Endereco: {addr[:10]}...", 
                fontsize=10, transform=ax.transAxes)
        
        bets = list(info['positions'].items())[:5]
        bet_str = " | ".join([f"{m.split('-')[0]}:{d}" for m, d in bets])
        ax.text(0.02, 0.15, f"Apostas: {bet_str}", fontsize=9, style='italic', 
                transform=ax.transAxes)
        
        ax.set_xticks([])
        ax.set_yticks([])

    plt.suptitle("Cadeia de Consenso Estratégico (Evolução do Caminho A*)", y=1.02, fontsize=14)
    plt.tight_layout()
    plt.savefig('latex/figures/strategic_chain.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Salvo: strategic_chain.png")
else:
    print("AVISO: Caminho vazio, nao foi possivel gerar strategic_chain.png")

print("=" * 60)
print("CONCLUIDO!")
