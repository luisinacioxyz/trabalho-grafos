# Estudo Comparativo de Algoritmos de Caminho Mínimo Aplicados ao Polymarket

Este repositório contém o código fonte desenvolvido para o trabalho acadêmico de análise comparativa entre algoritmos clássicos de busca em grafos (Dijkstra, A*) e abordagens modernas (BMSSP), aplicados tanto em cenários sintéticos controlados (grades) quanto em um cenário de análise de dados financeiros (Polymarket).

## 📂 Estrutura dos Arquivos

### 🧠 Algoritmos
Implementações puras em Python 3.11, focadas em legibilidade e comparabilidade.

*   `dijkstra.py`: Implementação clássica do algoritmo de Dijkstra usando heap binário (`heapq`). Serve como baseline de performance e corretude.
*   `a_star.py`: Implementação do algoritmo A* (A-Star) com suporte a heurísticas customizáveis. Inclui heurística de **Distância Manhattan** para grades e **Distância de Jaccard** para grafos de similaridade.
*   `duan_bmssp.py`: Implementação simplificada do algoritmo *Batched Multi-Source Shortest Path* (Duan et al., 2025), que propõe o processamento de vértices em lotes para reduzir o overhead da fila de prioridade.

### 📊 Dados e Modelagem (Polymarket)
*   `wallet_graph.py`: Script responsável pela geração do grafo de estratégias de investimento.
    *   Gera carteiras sintéticas baseadas na distribuição real de categorias do Polymarket (Crypto, Politics, Sports, etc.).
    *   Calcula o **Índice de Jaccard** entre portfólios para definir arestas de similaridade.
    *   Modela o problema como uma navegação em um "Strategy Manifold".

### 📈 Visualização e Benchmarks
*   `generate_jaccard_plots.py`: Gera as visualizações principais do estudo de caso do Polymarket:
    *   *Strategy Manifold*: Grafo colorido por perfil de investidor.
    *   *Strategic Chain*: Caminho passo-a-passo encontrado pelo A* entre perfis distintos.
*   `benchmark.py`: Script para execução de testes de performance massivos em grafos de grade (Grid Graphs), medindo tempo e nós visitados.
*   `generate_plots.py`: Gera gráficos comparativos de eficiência (curvas de performance) baseados nos dados do benchmark.

## 🚀 Como Executar

Para gerar a visualização do grafo de estratégias do Polymarket e ver o A* em ação:

```bash
python generate_jaccard_plots.py
```

Isso gerará os arquivos `jaccard_manifold.png` e `strategic_chain.png`.

Para rodar os benchmarks comparativos em grades:

```bash
python benchmark.py
```

## 📝 Notas sobre os Dados

Os dados de carteiras utilizados neste projeto são **sintéticos**, gerados probabilisticamente para refletir a distribuição de categorias observada na plataforma Polymarket real. O grafo modela a similaridade estratégica sem expor dados sensíveis de investidores reais.

---
**Autor:** Luís Inácio
**Disciplina:** Algoritmos em Grafos
**Ano:** 2025
