# dependency_analyzer.py
from collections import defaultdict, deque
import networkx as nx
import matplotlib.pyplot as plt


class DependencyGraph:
    """
    Класс для представления графа зависимостей.
    """
    def __init__(self):
        self.graph = defaultdict(dict)  # {node: {dependency: weight}}
        self.nodes = set()

    def add_component(self, name: str):
        """Добавляет вершину в граф."""
        self.nodes.add(name)
        if name not in self.graph:
            self.graph[name] = {}

    def add_dependency(self, from_node: str, to_node: str, weight: int = 1):
        """
        Добавляет зависимость (ребро) from_node -> to_node.
        weight - вес зависимости (например, время сборки).
        """
        self.add_component(from_node)
        self.add_component(to_node)
        self.graph[from_node][to_node] = weight

    def is_acyclic(self) -> bool:
        """Проверяет, есть ли цикл в графе."""
        try:
            nx.find_cycle(self.to_networkx_graph(), orientation="original")
            return False
        except nx.NetworkXNoCycle:
            return True

    def get_topological_order(self):
        """Возвращает порядок сборки (топологическую сортировку) или None, если есть цикл."""
        if not self.is_acyclic():
            print("❌ Обнаружен цикл — проект невозможно собрать.")
            return None
        order = list(nx.topological_sort(self.to_networkx_graph()))
        return order

    def to_networkx_graph(self):
        """Преобразует внутреннее представление в граф networkx."""
        G = nx.DiGraph()
        for node, deps in self.graph.items():
            for dep, w in deps.items():
                G.add_edge(node, dep, weight=w)
        return G

    def visualize(self):
        """Визуализация графа зависимостей."""
        G = self.to_networkx_graph()
        pos = nx.spring_layout(G)
        labels = nx.get_edge_attributes(G, 'weight')
        plt.figure(figsize=(8, 6))
        nx.draw(G, pos, with_labels=True, node_color='skyblue', node_size=2000, font_size=10, arrows=True)
        nx.draw_networkx_edge_labels(G, pos, edge_labels=labels)
        plt.title("Граф зависимостей проекта")
        plt.show()

    def critical_path(self):
        """Находит критический путь по весам рёбер."""
        G = self.to_networkx_graph()
        if not nx.is_directed_acyclic_graph(G):
            print("❌ Критический путь не может быть найден — граф содержит цикл.")
            return None

        length, path = nx.algorithms.dag.dag_longest_path_length(G, weight='weight'), nx.algorithms.dag.dag_longest_path(G, weight='weight')
        print(f"Критический путь: {' → '.join(path)} (вес = {length})")
        return path


class DependencyAnalyzer:
    """
    Анализ зависимостей (BFS, DFS).
    """
    def __init__(self, dep_graph: DependencyGraph):
        self.graph = dep_graph
        self.dfs_cache = {}

    def find_dependencies_bfs(self, start):
        """
        Поиск зависимостей по уровням (BFS).
        Возвращает список уровней зависимостей.
        """
        visited = set()
        queue = deque([(start, 0)])
        levels = defaultdict(list)

        while queue:
            node, level = queue.popleft()
            for dep in self.graph.graph.get(node, {}):
                if dep not in visited:
                    visited.add(dep)
                    levels[level].append(dep)
                    queue.append((dep, level + 1))

        # Преобразуем в список уровней
        return [deps for deps in levels.values()]

    def find_dependencies_dfs(self, start):
        """
        Поиск всех зависимостей через DFS (с кэшированием результатов).
        """
        if start in self.dfs_cache:
            return self.dfs_cache[start]

        visited = set()

        def dfs(node):
            for dep in self.graph.graph.get(node, {}):
                if dep not in visited:
                    visited.add(dep)
                    dfs(dep)

        dfs(start)
        self.dfs_cache[start] = visited
        return visited


# ======================
# Пример использования
# ======================
if __name__ == "__main__":
    dg = DependencyGraph()

    # Пример из задания
    dg.add_dependency("A", "B")
    dg.add_dependency("A", "C")
    dg.add_dependency("B", "D")
    dg.add_dependency("C", "D")
    dg.add_dependency("C", "E")
    dg.add_dependency("E", "B")

    # Проверка на циклы и топологическая сортировка
    order = dg.get_topological_order()
    if order:
        print("✅ Топологическая сортировка:", order)

    # Анализ зависимостей
    analyzer = DependencyAnalyzer(dg)
    bfs_result = analyzer.find_dependencies_bfs("A")
    dfs_result = analyzer.find_dependencies_dfs("A")

    print("🔍 BFS для A:", bfs_result)
    print("🔍 DFS для A:", dfs_result)

    # Визуализация графа
    dg.visualize()

    # Критический путь
    dg.critical_path()
