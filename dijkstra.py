"""
Dijkstra's Algorithm - Implementação do Zero
Algoritmos em Grafos - Trabalho 2025

Complexidade: O(m + n log n) com heap binário
"""
import heapq
import time
from typing import Dict, List, Tuple, Optional, Any


def dijkstra(
    graph: Dict[Any, List[Tuple[Any, float]]],
    source: Any,
    target: Optional[Any] = None
) -> Tuple[Dict[Any, float], Dict[Any, Any], Dict[str, Any]]:
    """
    Algoritmo de Dijkstra clássico com heap binário.
    
    Args:
        graph: Grafo como dicionário de adjacências.
               Formato: {node: [(neighbor, weight), ...]}
        source: Nó de origem
        target: Nó de destino (opcional, para parar cedo)
    
    Returns:
        dist: Distâncias mínimas do source para cada nó
        prev: Predecessores para reconstruir caminho
        stats: Estatísticas de execução
    """
    start_time = time.perf_counter()
    
    # Inicialização
    dist: Dict[Any, float] = {source: 0}
    prev: Dict[Any, Any] = {}
    visited: set = set()
    
    # Heap: (distância, nó)
    heap: List[Tuple[float, Any]] = [(0, source)]
    
    # Métricas
    nodes_visited = 0
    relaxations = 0
    
    while heap:
        d, u = heapq.heappop(heap)
        
        # Ignorar se já visitado (pode haver duplicatas no heap)
        if u in visited:
            continue
            
        visited.add(u)
        nodes_visited += 1
        
        # Parar se chegamos ao destino
        if target is not None and u == target:
            break
        
        # Relaxar arestas
        for v, weight in graph.get(u, []):
            if v not in visited:
                new_dist = d + weight
                relaxations += 1
                
                if new_dist < dist.get(v, float('inf')):
                    dist[v] = new_dist
                    prev[v] = u
                    heapq.heappush(heap, (new_dist, v))
    
    end_time = time.perf_counter()
    
    stats = {
        'nodes_visited': nodes_visited,
        'relaxations': relaxations,
        'time_ms': (end_time - start_time) * 1000,
        'algorithm': 'dijkstra'
    }
    
    return dist, prev, stats


def reconstruct_path(prev: Dict[Any, Any], source: Any, target: Any) -> List[Any]:
    """
    Reconstrói o caminho do source ao target usando o dicionário de predecessores.
    """
    if target not in prev and target != source:
        return []  # Caminho não existe
    
    path = [target]
    current = target
    
    while current != source:
        current = prev.get(current)
        if current is None:
            return []  # Caminho quebrado
        path.append(current)
    
    return path[::-1]


# --- Testes Básicos ---
if __name__ == "__main__":
    # Grafo de teste simples
    test_graph = {
        'A': [('B', 1), ('C', 4)],
        'B': [('A', 1), ('C', 2), ('D', 5)],
        'C': [('A', 4), ('B', 2), ('D', 1)],
        'D': [('B', 5), ('C', 1)]
    }
    
    print("=== Teste Dijkstra ===")
    dist, prev, stats = dijkstra(test_graph, 'A', 'D')
    
    print(f"Distâncias de A: {dist}")
    print(f"Caminho A->D: {reconstruct_path(prev, 'A', 'D')}")
    print(f"Stats: {stats}")
    
    # Validação
    assert dist['D'] == 4, f"Esperado 4, obteve {dist['D']}"
    assert reconstruct_path(prev, 'A', 'D') == ['A', 'B', 'C', 'D']
    print("✓ Todos os testes passaram!")
