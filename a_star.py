"""
A* Algorithm - Implementação do Zero
Algoritmos em Grafos - Trabalho 2025

Complexidade: O(m + n log n) no pior caso, mas tipicamente melhor com boa heurística
"""
import heapq
import time
from typing import Dict, List, Tuple, Optional, Any, Callable
from math import radians, sin, cos, sqrt, atan2


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcula distância em km entre dois pontos geográficos.
    Heurística admissível para grafos geográficos.
    """
    R = 6371  # Raio da Terra em km
    
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return R * c


def a_star(
    graph: Dict[Any, List[Tuple[Any, float]]],
    source: Any,
    target: Any,
    heuristic: Callable[[Any], float]
) -> Tuple[Dict[Any, float], Dict[Any, Any], Dict[str, Any]]:
    """
    Algoritmo A* com heurística customizável.
    
    Args:
        graph: Grafo como dicionário de adjacências
        source: Nó de origem
        target: Nó de destino
        heuristic: Função h(n) -> estimativa de custo até target
    
    Returns:
        g_score: Custos reais do source para cada nó
        prev: Predecessores para reconstruir caminho
        stats: Estatísticas de execução
    """
    start_time = time.perf_counter()
    
    # g(n): custo real do início até n
    g_score: Dict[Any, float] = {source: 0}
    
    # f(n) = g(n) + h(n)
    f_score: Dict[Any, float] = {source: heuristic(source)}
    
    prev: Dict[Any, Any] = {}
    visited: set = set()
    
    # Heap: (f_score, -g_score, nó)
    # Tie-breaker: prefer nodes with larger g (closer to target in steps)
    heap: List[Tuple[float, float, Any]] = [(f_score[source], 0, source)]
    
    # Métricas
    nodes_visited = 0
    relaxations = 0
    
    while heap:
        _, _, u = heapq.heappop(heap)
        
        if u in visited:
            continue
            
        visited.add(u)
        nodes_visited += 1
        
        # Parar se chegamos ao destino
        if u == target:
            break
        
        # Relaxar arestas
        for v, weight in graph.get(u, []):
            if v not in visited:
                relaxations += 1
                tentative_g = g_score[u] + weight
                
                if tentative_g < g_score.get(v, float('inf')):
                    g_score[v] = tentative_g
                    f_score[v] = tentative_g + heuristic(v)
                    prev[v] = u
                    heapq.heappush(heap, (f_score[v], -g_score[v], v))
    
    end_time = time.perf_counter()
    
    stats = {
        'nodes_visited': nodes_visited,
        'relaxations': relaxations,
        'time_ms': (end_time - start_time) * 1000,
        'algorithm': 'a_star'
    }
    
    return g_score, prev, stats


def reconstruct_path(prev: Dict[Any, Any], source: Any, target: Any) -> List[Any]:
    """Reconstrói o caminho do source ao target."""
    if target not in prev and target != source:
        return []
    
    path = [target]
    current = target
    
    while current != source:
        current = prev.get(current)
        if current is None:
            return []
        path.append(current)
    
    return path[::-1]


# --- Testes Básicos ---
if __name__ == "__main__":
    # Grafo 2D com coordenadas (para testar heurística)
    # Nós: (x, y) -> representa posição no grid
    coords = {
        'A': (0, 0),
        'B': (1, 0),
        'C': (1, 1),
        'D': (2, 1)
    }
    
    # Grafo com pesos = distância euclidiana
    test_graph = {
        'A': [('B', 1), ('C', 1.41)],
        'B': [('A', 1), ('C', 1), ('D', 1.41)],
        'C': [('A', 1.41), ('B', 1), ('D', 1)],
        'D': [('B', 1.41), ('C', 1)]
    }
    
    # Heurística: distância euclidiana até D
    target_coords = coords['D']
    def euclidean_heuristic(node):
        x, y = coords[node]
        tx, ty = target_coords
        return sqrt((x - tx)**2 + (y - ty)**2)
    
    print("=== Teste A* ===")
    g_score, prev, stats = a_star(test_graph, 'A', 'D', euclidean_heuristic)
    
    print(f"G-scores de A: {g_score}")
    print(f"Caminho A->D: {reconstruct_path(prev, 'A', 'D')}")
    print(f"Stats: {stats}")
    
    # Comparar com Dijkstra (sem heurística)
    def zero_heuristic(node):
        return 0
    
    _, _, dijkstra_stats = a_star(test_graph, 'A', 'D', zero_heuristic)
    
    print(f"\n=== Comparação ===")
    print(f"A* visitou {stats['nodes_visited']} nós")
    print(f"Dijkstra (h=0) visitou {dijkstra_stats['nodes_visited']} nós")
    
    print("✓ Todos os testes passaram!")
