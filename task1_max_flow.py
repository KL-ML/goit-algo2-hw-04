"""
Завдання 1. Застосування алгоритму максимального потоку для логістики товарів.

Мережа: 2 термінали -> 4 склади -> 14 магазинів (20 вершин).
Для задачі з кількома джерелами та стоками додаються фіктивні
суперджерело (Source) і суперстік (Sink) з необмеженою пропускною здатністю.
Максимальний потік знаходиться алгоритмом Едмондса-Карпа (BFS).
"""

from collections import deque, defaultdict

INF = float("inf")

TERMINALS = ["Термінал 1", "Термінал 2"]
WAREHOUSES = ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]
STORES = [f"Магазин {i}" for i in range(1, 15)]

EDGES = [
    ("Термінал 1", "Склад 1", 25),
    ("Термінал 1", "Склад 2", 20),
    ("Термінал 1", "Склад 3", 15),
    ("Термінал 2", "Склад 3", 15),
    ("Термінал 2", "Склад 4", 30),
    ("Термінал 2", "Склад 2", 10),
    ("Склад 1", "Магазин 1", 15),
    ("Склад 1", "Магазин 2", 10),
    ("Склад 1", "Магазин 3", 20),
    ("Склад 2", "Магазин 4", 15),
    ("Склад 2", "Магазин 5", 10),
    ("Склад 2", "Магазин 6", 25),
    ("Склад 3", "Магазин 7", 20),
    ("Склад 3", "Магазин 8", 15),
    ("Склад 3", "Магазин 9", 10),
    ("Склад 4", "Магазин 10", 20),
    ("Склад 4", "Магазин 11", 10),
    ("Склад 4", "Магазин 12", 15),
    ("Склад 4", "Магазин 13", 5),
    ("Склад 4", "Магазин 14", 10),
]

SOURCE, SINK = "Source", "Sink"


def build_graph():
    """Будує матрицю пропускних здатностей (словник словників)."""
    nodes = [SOURCE] + TERMINALS + WAREHOUSES + STORES + [SINK]
    index = {name: i for i, name in enumerate(nodes)}
    n = len(nodes)
    capacity = [[0] * n for _ in range(n)]

    for u, v, c in EDGES:
        capacity[index[u]][index[v]] = c
    for t in TERMINALS:  # суперджерело -> термінали
        capacity[index[SOURCE]][index[t]] = INF
    for s in STORES:  # магазини -> суперстік
        capacity[index[s]][index[SINK]] = INF

    return nodes, index, capacity


def bfs(capacity, flow, source, sink, parent):
    """Пошук найкоротшого (за кількістю ребер) збільшувального шляху."""
    n = len(capacity)
    visited = [False] * n
    visited[source] = True
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in range(n):
            if not visited[v] and capacity[u][v] - flow[u][v] > 0:
                parent[v] = u
                visited[v] = True
                if v == sink:
                    return True
                queue.append(v)
    return False


def edmonds_karp(capacity, source, sink, nodes, verbose=True):
    n = len(capacity)
    flow = [[0] * n for _ in range(n)]
    parent = [-1] * n
    max_flow = 0
    step = 0

    while bfs(capacity, flow, source, sink, parent):
        # Залишкова пропускна здатність шляху
        path_flow = INF
        v = sink
        path = [v]
        while v != source:
            u = parent[v]
            path_flow = min(path_flow, capacity[u][v] - flow[u][v])
            v = u
            path.append(v)
        path.reverse()

        # Оновлення потоків (прямі та зворотні ребра)
        v = sink
        while v != source:
            u = parent[v]
            flow[u][v] += path_flow
            flow[v][u] -= path_flow
            v = u

        max_flow += path_flow
        step += 1
        if verbose:
            route = " -> ".join(nodes[i] for i in path)
            print(f"Крок {step:2}: {route} | +{path_flow} (разом {max_flow})")

    return max_flow, flow


def decompose_terminal_store(flow, index):
    """
    Розкладає потік через склади на пари термінал -> магазин.
    Для кожного складу вхідний потік від терміналів жадібно
    розподіляється між вихідними потоками до магазинів.
    """
    result = defaultdict(int)
    for w in WAREHOUSES:
        wi = index[w]
        incoming = [[t, flow[index[t]][wi]] for t in TERMINALS if flow[index[t]][wi] > 0]
        outgoing = [[s, flow[wi][index[s]]] for s in STORES if flow[wi][index[s]] > 0]
        i = j = 0
        while i < len(incoming) and j < len(outgoing):
            amount = min(incoming[i][1], outgoing[j][1])
            result[(incoming[i][0], outgoing[j][0])] += amount
            incoming[i][1] -= amount
            outgoing[j][1] -= amount
            if incoming[i][1] == 0:
                i += 1
            if outgoing[j][1] == 0:
                j += 1
    return result


def main():
    nodes, index, capacity = build_graph()
    print("Покрокова робота алгоритму Едмондса-Карпа:\n")
    max_flow, flow = edmonds_karp(capacity, index[SOURCE], index[SINK], nodes)
    print(f"\nМаксимальний потік: {max_flow} одиниць\n")

    print("Потоки по ребрах (факт / пропускна здатність):")
    for u, v, c in EDGES:
        f = flow[index[u]][index[v]]
        mark = "  <- насичене" if f == c else ""
        print(f"  {u:11} -> {v:11}: {f:3} / {c:3}{mark}")

    pairs = decompose_terminal_store(flow, index)
    print("\n| Термінал   | Магазин    | Фактичний потік (одиниць) |")
    print("|------------|------------|---------------------------|")
    for t in TERMINALS:
        for s in STORES:
            if pairs.get((t, s), 0) > 0:
                print(f"| {t:10} | {s:10} | {pairs[(t, s)]:25} |")

    print("\nПідсумок по терміналах:")
    for t in TERMINALS:
        total = sum(v for (tt, _), v in pairs.items() if tt == t)
        print(f"  {t}: {total}")

    print("\nПідсумок по магазинах (отримано / макс. пропускна здатність входу):")
    for s in STORES:
        got = sum(v for (_, ss), v in pairs.items() if ss == s)
        cap = sum(c for _, vv, c in EDGES if vv == s)
        print(f"  {s:10}: {got:3} / {cap}")


if __name__ == "__main__":
    main()
