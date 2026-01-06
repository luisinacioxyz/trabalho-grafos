"""
Visualizacao de Grafos - Algoritmos em Grafos 2025
Gera graficos para o relatorio LaTeX
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from collections import Counter

# Criar diretorio para figuras
os.makedirs('latex/figures', exist_ok=True)


def plot_algorithm_comparison():
    """
    Grafico de barras comparando nos visitados pelos 3 algoritmos
    """
    # Dados do benchmark
    graphs = ['Grid 10x10', 'Grid 50x50', 'Polymarket']
    
    dijkstra = [100, 2500, 35]
    a_star = [19, 99, None]  # A* nao se aplica ao Polymarket
    bmssp = [100, 2500, 50]
    
    x = np.arange(len(graphs))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars1 = ax.bar(x - width, dijkstra, width, label='Dijkstra', color='#2196F3')
    bars2 = ax.bar(x, [19, 99, 0], width, label='A*', color='#4CAF50')
    bars3 = ax.bar(x + width, bmssp, width, label='BMSSP', color='#FF9800')
    
    ax.set_ylabel('Nós Visitados', fontsize=12)
    ax.set_title('Comparação de Nós Visitados por Algoritmo', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(graphs)
    ax.legend()
    ax.set_yscale('log')
    
    # Adicionar valores nas barras
    for bar in bars1:
        height = bar.get_height()
        ax.annotate(f'{int(height)}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)
    
    for bar in bars2:
        height = bar.get_height()
        if height > 0:
            ax.annotate(f'{int(height)}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points",
                        ha='center', va='bottom', fontsize=9)
    
    for bar in bars3:
        height = bar.get_height()
        ax.annotate(f'{int(height)}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('latex/figures/comparison_nodes.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Salvo: latex/figures/comparison_nodes.png")


def plot_time_comparison():
    """
    Grafico de tempo de execucao
    """
    graphs = ['Grid 10x10', 'Grid 50x50', 'Polymarket']
    
    dijkstra = [6.4, 5.9, 0.15]
    a_star = [0.3, 0.6, 0]
    bmssp = [1.1, 9.3, 0.28]
    
    x = np.arange(len(graphs))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars1 = ax.bar(x - width, dijkstra, width, label='Dijkstra', color='#2196F3')
    bars2 = ax.bar(x, a_star, width, label='A*', color='#4CAF50')
    bars3 = ax.bar(x + width, bmssp, width, label='BMSSP', color='#FF9800')
    
    ax.set_ylabel('Tempo (ms)', fontsize=12)
    ax.set_title('Tempo de Execução por Algoritmo', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(graphs)
    ax.legend()
    
    plt.tight_layout()
    plt.savefig('latex/figures/comparison_time.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Salvo: latex/figures/comparison_time.png")


def plot_astar_reduction():
    """
    Grafico mostrando reducao do A* em relacao ao Dijkstra
    """
    sizes = [10, 20, 30, 40, 50]
    dijkstra_nodes = [100, 400, 900, 1600, 2500]
    astar_nodes = [19, 39, 59, 79, 99]
    
    reduction = [(1 - a/d) * 100 for d, a in zip(dijkstra_nodes, astar_nodes)]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Grafico 1: Nos visitados
    ax1.plot(sizes, dijkstra_nodes, 'b-o', linewidth=2, markersize=8, label='Dijkstra')
    ax1.plot(sizes, astar_nodes, 'g-s', linewidth=2, markersize=8, label='A*')
    ax1.fill_between(sizes, astar_nodes, dijkstra_nodes, alpha=0.3, color='green', label='Economia')
    ax1.set_xlabel('Tamanho do Grid (n×n)', fontsize=12)
    ax1.set_ylabel('Nós Visitados', fontsize=12)
    ax1.set_title('Eficiência do A* vs Dijkstra', fontsize=14, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Grafico 2: Reducao percentual
    ax2.bar(sizes, reduction, color='#4CAF50', edgecolor='black')
    ax2.set_xlabel('Tamanho do Grid (n×n)', fontsize=12)
    ax2.set_ylabel('Redução (%)', fontsize=12)
    ax2.set_title('Redução de Nós Visitados pelo A*', fontsize=14, fontweight='bold')
    ax2.set_ylim(0, 100)
    
    for i, (s, r) in enumerate(zip(sizes, reduction)):
        ax2.annotate(f'{r:.0f}%', xy=(s, r), xytext=(0, 3),
                     textcoords="offset points", ha='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('latex/figures/astar_efficiency.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Salvo: latex/figures/astar_efficiency.png")


def plot_polymarket_categories():
    """
    Grafico de pizza das categorias do Polymarket
    """
    # Dados simulados (serao substituidos por dados reais)
    categories = {
        'Crypto': 25,
        'Politics': 15,
        'Sports': 12,
        'Economics': 10,
        'Tech': 8,
        'Other': 30
    }
    
    fig, ax = plt.subplots(figsize=(8, 8))
    
    colors = ['#F7931A', '#3498db', '#27ae60', '#9b59b6', '#e74c3c', '#95a5a6']
    explode = (0.05, 0, 0, 0, 0, 0)
    
    wedges, texts, autotexts = ax.pie(
        categories.values(),
        labels=categories.keys(),
        autopct='%1.1f%%',
        colors=colors,
        explode=explode,
        startangle=90,
        shadow=True
    )
    
    ax.set_title('Distribuição de Mercados por Categoria', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('latex/figures/polymarket_categories.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Salvo: latex/figures/polymarket_categories.png")


def plot_complexity_theoretical():
    """
    Grafico teorico das complexidades
    """
    n = np.logspace(1, 7, 100)  # 10 a 10^7
    
    dijkstra = n * np.log2(n)  # O(m log n), assumindo m = O(n)
    bmssp = n * np.log2(n)**(2/3)  # O(m log^{2/3} n)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.loglog(n, dijkstra, 'b-', linewidth=2, label=r'Dijkstra: $O(m \log n)$')
    ax.loglog(n, bmssp, 'r--', linewidth=2, label=r'BMSSP: $O(m \log^{2/3} n)$')
    
    ax.axvline(x=1e6, color='gray', linestyle=':', alpha=0.5)
    ax.annotate('n = 10⁶', xy=(1e6, 1e4), fontsize=10, color='gray')
    
    ax.set_xlabel('Número de Vértices (n)', fontsize=12)
    ax.set_ylabel('Operações', fontsize=12)
    ax.set_title('Complexidade Teórica: Dijkstra vs BMSSP', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3, which='both')
    
    plt.tight_layout()
    plt.savefig('latex/figures/complexity_theory.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Salvo: latex/figures/complexity_theory.png")


if __name__ == "__main__":
    print("Gerando graficos para o relatorio...\n")
    
    plot_algorithm_comparison()
    plot_time_comparison()
    plot_astar_reduction()
    plot_polymarket_categories()
    plot_complexity_theoretical()
    
    print("\nTodos os graficos foram gerados em latex/figures/")
