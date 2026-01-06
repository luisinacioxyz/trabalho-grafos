"""
Benchmark - Comparação de Algoritmos de Caminho Mínimo
Algoritmos em Grafos - Trabalho 2025
"""
import random
import time
from typing import Dict, List, Tuple, Any
import sys
import os

# Adicionar diretorio atual (src) ao path para permitir imports
sys.path.insert(0, os.path.dirname(__file__))

from algorithms.dijkstra import dijkstra, reconstruct_path
from algorithms.a_star import a_star, haversine
from algorithms.duan_bmssp import bmssp


def generate_grid_graph(rows: int, cols: int) -> Tuple[Dict, Dict[Any, Tuple[float, float]]]:
    """
    Gera um grafo de grid 2D.
    
    Returns:
        graph: Grafo de adjacências
        coords: Coordenadas de cada nó
    """
    graph = {}
    coords = {}
    
    for r in range(rows):
        for c in range(cols):
            node = (r, c)
            coords[node] = (r, c)
            neighbors = []
            
            # Vizinhos: cima, baixo, esquerda, direita
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    # Peso = distância euclidiana = 1
                    neighbors.append(((nr, nc), 1.0))
            
            graph[node] = neighbors
    
    return graph, coords


def generate_random_graph(n: int, density: float = 0.3) -> Dict:
    """
    Gera um grafo aleatório com n nós.
    """
    graph = {i: [] for i in range(n)}
    
    for i in range(n):
        for j in range(n):
            if i != j and random.random() < density:
                weight = random.uniform(1, 10)
                graph[i].append((j, weight))
    
    return graph


def run_benchmark(graph: Dict, source: Any, target: Any, 
                  coords: Dict = None) -> Dict[str, Dict]:
    """
    Executa benchmark comparando os 3 algoritmos.
    """
    results = {}
    
    # 1. Dijkstra
    dist_d, prev_d, stats_d = dijkstra(graph, source, target)
    path_d = reconstruct_path(prev_d, source, target)
    results['dijkstra'] = {
        'distance': dist_d.get(target, float('inf')),
        'path_length': len(path_d),
        **stats_d
    }
    
    # 2. A* (se temos coordenadas)
    if coords:
        def heuristic(node):
            if node not in coords or target not in coords:
                return 0
            # Heuristica de Manhattan (ideal para grids 4-conectados)
            x1, y1 = coords[node]
            x2, y2 = coords[target]
            return abs(x1 - x2) + abs(y1 - y2)
        
        dist_a, prev_a, stats_a = a_star(graph, source, target, heuristic)
        path_a = reconstruct_path(prev_a, source, target)
        results['a_star'] = {
            'distance': dist_a.get(target, float('inf')),
            'path_length': len(path_a),
            **stats_a
        }
    
    # 3. BMSSP
    dist_b, prev_b, stats_b = bmssp(graph, source, target)
    path_b = reconstruct_path(prev_b, source, target)
    results['bmssp'] = {
        'distance': dist_b.get(target, float('inf')),
        'path_length': len(path_b),
        'nodes_visited': stats_b.get('nodes_visited', 0),
        'relaxations': stats_b.get('relaxations', 0),
        'time_ms': stats_b.get('time_ms', 0),
        'algorithm': 'bmssp'
    }
    
    return results


def print_comparison_table(results: Dict[str, Dict]):
    """Imprime tabela comparativa."""
    print("\n" + "="*70)
    print(f"{'Algoritmo':<15} {'Distância':<12} {'Nós Visitados':<15} {'Tempo (ms)':<12}")
    print("="*70)
    
    for algo, data in results.items():
        dist = data.get('distance', float('inf'))
        nodes = data.get('nodes_visited', data.get('nodes_processed', 'N/A'))
        time_ms = data.get('time_ms', 0)
        print(f"{algo:<15} {dist:<12.2f} {str(nodes):<15} {time_ms:<12.4f}")
    
    print("="*70)


# --- Main ---
if __name__ == "__main__":
    print("="*70)
    print("BENCHMARK: Algoritmos de Caminho Mínimo")
    print("="*70)
    
    # Teste 1: Grid pequeno
    print("\n### Teste 1: Grid 10x10 ###")
    graph, coords = generate_grid_graph(10, 10)
    source, target = (0, 0), (9, 9)
    results = run_benchmark(graph, source, target, coords)
    print_comparison_table(results)
    
    # Teste 2: Grid médio
    print("\n### Teste 2: Grid 20x20 ###")
    graph, coords = generate_grid_graph(20, 20)
    source, target = (0, 0), (19, 19)
    results = run_benchmark(graph, source, target, coords)
    print_comparison_table(results)
    
    # Teste 3: Grid grande
    print("\n### Teste 3: Grid 50x50 ###")
    graph, coords = generate_grid_graph(50, 50)
    source, target = (0, 0), (49, 49)
    results = run_benchmark(graph, source, target, coords)
    print_comparison_table(results)
    
    # Teste 4: Grafo aleatório
    print("\n### Teste 4: Grafo Aleatório (100 nós, 30% densidade) ###")
    graph = generate_random_graph(100, 0.3)
    results = run_benchmark(graph, 0, 99)
    print_comparison_table(results)
    
    print("\n[OK] Benchmark concluido!")
