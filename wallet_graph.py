"""
Polymarket Wallet Correlation Graph (Strategy Manifold Edition)
Algoritmos em Grafos - Trabalho 2025

Constroi grafo de correlacao estrategica entre carteiras de WHALES.
- Nos: Carteiras com PnL > $50k
- Arestas: Similaridade de Jaccard > 0.15
- Peso: 1 - Jaccard (Distancia no Espaco de Estrategia)

Perspectiva Inovadora: "Cadeia de Consenso Estrategico"
O A* navega nao por ranking, mas por evolucao de portfolio,
encontrando o caminho mais logico entre um Especialista e um Generalista.
"""
import json
import urllib.request
import os
import random
from typing import Dict, List, Tuple, Set, Any
from collections import defaultdict
import heapq
import math

GAMMA_API = "https://gamma-api.polymarket.com"



def generate_simulated_wallets(n: int = 50) -> List[Dict]:
    """
    Gera dados simulados de WHALES (PnL > $50k) para analise de alto nivel.
    Perfis baseados na distribuicao real do Polymarket:
        - Crypto: 25%
        - Politics: 15%
        - Sports: 12%
        - Economics: 10%
        - Tech: 8%
        - Diversified: 30%
    """
    random.seed(42)
    
    # Perfis de investimento com keywords associadas
    profiles = {
        'CRYPTO': {
            'weight': 0.25,
            'keywords': ["btc", "eth", "sol", "bitcoin", "ethereum", "crypto", "defi", "nft"]
        },
        'POLITICS': {
            'weight': 0.15,
            'keywords': ["trump", "biden", "election", "senate", "house", "congress", "vote"]
        },
        'SPORTS': {
            'weight': 0.12,
            'keywords': ["nba", "nfl", "soccer", "superbowl", "olympics", "champion", "world-cup"]
        },
        'ECONOMICS': {
            'weight': 0.10,
            'keywords': ["fed", "rate", "inflation", "recession", "gdp", "unemployment", "cpi"]
        },
        'TECH': {
            'weight': 0.08,
            'keywords': ["nvidia", "openai", "apple", "google", "ai", "ipo", "spacex", "tesla"]
        },
        'DIVERSIFIED': {
            'weight': 0.30,
            'keywords': []  # Aposta em tudo
        }
    }
    
    # Mercados simulados por categoria
    markets = {
        'CRYPTO': ["btc-above-110k", "eth-above-4000", "sol-above-200", "bitcoin-etf-inflows", "defi-tvl-100b"],
        'POLITICS': ["trump-2028", "biden-approval-40", "senate-majority-dem", "house-majority-gop", "policy-reform"],
        'SPORTS': ["superbowl-winner-nfc", "nba-finals-west", "world-cup-2026-host", "olympics-2028-medals"],
        'ECONOMICS': ["fed-rate-cut-q1", "recession-2025", "inflation-below-3", "unemployment-below-4"],
        'TECH': ["nvidia-split-2025", "openai-ipo-2026", "apple-car-2027", "spacex-mars-2030", "ai-regulation"]
    }
    
    all_markets = [m for mlist in markets.values() for m in mlist]
    profile_names = list(profiles.keys())
    profile_weights = [profiles[p]['weight'] for p in profile_names]
    
    wallets = []
    for i in range(n):
        # PnL de Whale ($50k a $5M)
        pnl = random.randint(50000, 5000000)
        
        # Escolher perfil baseado na distribuicao real
        profile_name = random.choices(profile_names, weights=profile_weights, k=1)[0]
        
        # Selecionar mercados baseados no perfil
        wallet_markets = []
        if profile_name == 'DIVERSIFIED':
            # Generalista: pega de todas as categorias
            wallet_markets = random.sample(all_markets, random.randint(6, 12))
        else:
            # Especialista: foca na sua categoria (80%) + poucos outros (20%)
            own_markets = markets.get(profile_name, [])
            wallet_markets = [m for m in own_markets if random.random() < 0.85]
            
            # Adicionar alguns de outras categorias
            other_markets = [m for cat, mlist in markets.items() for m in mlist if cat != profile_name]
            wallet_markets += [m for m in random.sample(other_markets, min(3, len(other_markets))) if random.random() < 0.3]
        
        # Garantir minimo de 3 apostas
        if len(wallet_markets) < 3:
            wallet_markets = random.sample(all_markets, 3)
            
        # Posicoes (YES/NO)
        positions = {}
        for m in wallet_markets:
            # Crypto tende a ser bullish
            if any(k in m for k in ["btc", "eth", "sol"]):
                positions[m] = "YES" if random.random() < 0.7 else "NO"
            else:
                positions[m] = random.choice(["YES", "NO"])
        
        wallets.append({
            'address': f"0x{i:04x}...{random.randint(1000,9999):04x}",
            'pnl': pnl,
            'positions': positions,
            'profile': profile_name,
            'rank': i + 1
        })
    
    # Ordenar por PnL decrescente
    wallets.sort(key=lambda x: x['pnl'], reverse=True)
    for i, w in enumerate(wallets):
        w['rank'] = i + 1
    
    return wallets

    wallets.sort(key=lambda x: x['pnl'], reverse=True)
    for i, w in enumerate(wallets):
        w['rank'] = i + 1
    
    return wallets


def calculate_jaccard_similarity(pos1: Dict, pos2: Dict) -> float:
    """
    Calcula Indice de Jaccard entre duas carteiras.
    J(A, B) = |Intersecao| / |Uniao|
    Considera 'Intersecao' apenas apostas identicas (mesmo mercado E mesma direcao).
    """
    markets1 = set(f"{m}:{d}" for m, d in pos1.items())
    markets2 = set(f"{m}:{d}" for m, d in pos2.items())
    
    intersection = len(markets1 & markets2)
    union = len(markets1 | markets2)
    
    if union == 0:
        return 0.0
    
    return intersection / union


def build_wallet_correlation_graph(
    wallets: List[Dict]
) -> Tuple[Dict[str, List[Tuple[str, float]]], Dict[str, Dict]]:
    """
    Constroi grafo usando Similaridade de Jaccard.
    Nos: Carteiras de Whales
    Arestas: Jaccard > 0.15 (15% de similaridade)
    Peso: 1 - Jaccard (Distancia no espaco de estrategia)
    """
    graph: Dict[str, List[Tuple[str, float]]] = {}
    wallet_info: Dict[str, Dict] = {}
    
    for w in wallets:
        addr = w['address']
        graph[addr] = []
        wallet_info[addr] = w
    
    addrs = list(wallet_info.keys())
    for i, addr1 in enumerate(addrs):
        pos1 = wallet_info[addr1]['positions']
        
        for addr2 in addrs[i+1:]:
            pos2 = wallet_info[addr2]['positions']
            
            similarity = calculate_jaccard_similarity(pos1, pos2)
            
            # Limiar minimo de similaridade para criar aresta (filtro de ruido)
            if similarity > 0.15: 
                # Peso = "Distancia de Estrategia"
                # Se sao identicos (J=1), distancia = 0
                weight = 1.0 - similarity
                graph[addr1].append((addr2, weight))
                graph[addr2].append((addr1, weight))
                
    return graph, wallet_info


def a_star_wallet_graph(
    graph: Dict[str, List[Tuple[str, float]]],
    wallet_info: Dict[str, Dict],
    source: str,
    target: str
) -> Tuple[List[str], float, Dict]:
    """
    A* no Espaco de Estrategias.
    
    Heuristica: 1 - Jaccard(n, target)
    Estima o quao longe a estrategia da carteira 'n' esta da carteira 'target'.
    Isso guia o algoritmo para encontrar uma Evolucao de Portfolio.
    """
    import time
    start_time = time.perf_counter()
    
    target_positions = wallet_info[target]['positions']
    
    def heuristic(addr: str) -> float:
        """
        Distancia estimada ate o perfil do alvo.
        h(v) = 1 - Jaccard(v, target)
        Admissivel? Sim, pois cada passo no grafo (aresta) tem custo 1-JO(u,v).
        Pela desigualdade triangular da distancia de Jaccard.
        """
        current_positions = wallet_info[addr]['positions']
        similarity = calculate_jaccard_similarity(current_positions, target_positions)
        return (1.0 - similarity) * 0.9 # Fator 0.9 para garantir admissibilidade estrita
    
    g_score = {source: 0}
    f_score = {source: heuristic(source)}
    prev = {}
    visited = set()
    
    # Heap: (f_score, -g_score, node)
    heap = [(f_score[source], 0, source)]
    
    nodes_visited = 0
    
    while heap:
        _, _, u = heapq.heappop(heap)
        
        if u in visited:
            continue
            
        visited.add(u)
        nodes_visited += 1
        
        if u == target:
            break
            
        for v, weight in graph.get(u, []):
            if v in visited:
                continue
                
            tentative_g = g_score[u] + weight
            
            if tentative_g < g_score.get(v, float('inf')):
                g_score[v] = tentative_g
                f_score[v] = tentative_g + heuristic(v)
                prev[v] = u
                heapq.heappush(heap, (f_score[v], -g_score[v], v))
                
    path = []
    if target in visited:
        curr = target
        while curr:
            path.append(curr)
            curr = prev.get(curr)
        path = path[::-1]
        
    end_time = time.perf_counter()
    
    stats = {
        'nodes_visited': nodes_visited,
        'total_nodes': len(graph),
        'total_edges': sum(len(v) for v in graph.values()) // 2,
        'time_ms': (end_time - start_time) * 1000,
        'efficiency': (1 - nodes_visited / len(graph)) * 100
    }
    
    return path, g_score.get(target, float('inf')), stats


def dijkstra_wallet_graph(
    graph: Dict[str, List[Tuple[str, float]]],
    source: str,
    target: str
) -> Tuple[List[str], float, Dict]:
    """
    Dijkstra padrao para comparacao.
    """
    import time
    start_time = time.perf_counter()
    
    dist = {source: 0}
    prev = {}
    visited = set()
    
    heap = [(0, source)]
    nodes_visited = 0
    
    while heap:
        d, u = heapq.heappop(heap)
        
        if u in visited:
            continue
        
        visited.add(u)
        nodes_visited += 1
        
        if u == target:
            break
        
        for v, weight in graph.get(u, []):
            if v in visited:
                continue
            
            new_dist = d + weight
            if new_dist < dist.get(v, float('inf')):
                dist[v] = new_dist
                prev[v] = u
                heapq.heappush(heap, (new_dist, v))
                
    path = []
    if target in visited:
        curr = target
        while curr:
            path.append(curr)
            curr = prev.get(curr)
        path = path[::-1]
        
    end_time = time.perf_counter()
    
    stats = {
        'nodes_visited': nodes_visited,
        'total_nodes': len(graph),
        'time_ms': (end_time - start_time) * 1000
    }
    
    return path, dist.get(target, float('inf')), stats


def extract_investment_recommendations(
    path: List[str],
    wallet_info: Dict[str, Dict]
) -> Dict[str, Dict]:
    """
    Extrai apostas recomendadas do 'Caminho de Consenso'.
    """
    market_votes = defaultdict(lambda: {'YES': [], 'NO': [], 'profiles': []})
    
    for addr in path:
        info = wallet_info[addr]
        profile = info['profile']
        for market, direction in info['positions'].items():
            market_votes[market][direction].append(info['pnl'])
            if profile not in market_votes[market]['profiles']:
                market_votes[market]['profiles'].append(profile)
                
    recommendations = {}
    for market, votes in market_votes.items():
        yes_power = len(votes['YES'])
        no_power = len(votes['NO'])
        total = yes_power + no_power
        
        # Filtro de Consenso: >60% concordancia
        if total > 0:
            consensus = max(yes_power, no_power) / total
            if consensus >= 0.6:
                majority = 'YES' if yes_power > no_power else 'NO'
                recommendations[market] = {
                    'recommendation': majority,
                    'consensus': consensus,
                    'profiles': votes['profiles'],
                    'strength': total
                }
                
    return recommendations


def run_wallet_analysis():
    print("Executando Analise Jaccard Strategy Manifold...")
    # (Codigo de execucao similar ao anterior, adaptado para nova logica)
    # A execucao principal sera feita pelo generate_wallet_plots.py
    pass

if __name__ == "__main__":
    pass
