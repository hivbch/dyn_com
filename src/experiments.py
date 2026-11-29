
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt
import time

from pathlib import Path
from community_detection import detect_communities


# Папка для результатів
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


def generate_graph(nodes_per_community, communities_count=10):
    """
    Створює соціальний граф із заданою кількістю вершин.
    Кожна група користувачів має більше внутрішніх зв'язків.
    """

    graph = nx.planted_partition_graph(
        l=nodes_per_community,
        k=communities_count,
        p_in=0.3,
        p_out=0.01,
        seed=42
    )

    return graph


def run_experiments():

    # Розміри графів
    graph_sizes = [100, 500, 1000]

    results = []

    for size in graph_sizes:

        print("\n" + "=" * 45)
        print(f"Експеримент для графа з {size} вершинами")
        print("=" * 45)

        # Для кожного графа створюємо 10 спільнот
        nodes_per_community = size // 10

        graph = generate_graph(nodes_per_community)

        # Вимірювання часу виконання Louvain
        start_time = time.perf_counter()

        communities = detect_communities(graph)

        end_time = time.perf_counter()

        execution_time = end_time - start_time

        # Обчислення модульності
        modularity = nx.community.modularity(
            graph,
            communities
        )

        # Збереження результатів
        result = {
            "vertices": graph.number_of_nodes(),
            "edges": graph.number_of_edges(),
            "communities": len(communities),
            "execution_time": execution_time,
            "modularity": modularity
        }

        results.append(result)

        print(f"Вершин: {result['vertices']}")
        print(f"Ребер: {result['edges']}")
        print(f"Знайдено спільнот: {result['communities']}")
        print(f"Час виконання: {execution_time:.6f} секунд")
        print(f"Модульність: {modularity:.4f}")

    # Створення таблиці
    df = pd.DataFrame(results)

    # Збереження CSV
    df.to_csv(
        RESULTS_DIR / "experiment_results.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Побудова графіка часу виконання
    plt.figure(figsize=(9, 5))

    plt.plot(
        df["vertices"],
        df["execution_time"],
        marker="o"
    )

    plt.title("Залежність часу роботи Louvain від розміру графа")
    plt.xlabel("Кількість вершин")
    plt.ylabel("Час виконання (секунди)")
    plt.grid(True)

    plt.savefig(
        RESULTS_DIR / "execution_time.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # Побудова графіка модульності
    plt.figure(figsize=(9, 5))

    plt.plot(
        df["vertices"],
        df["modularity"],
        marker="o"
    )

    plt.title("Залежність модульності від розміру графа")
    plt.xlabel("Кількість вершин")
    plt.ylabel("Модульність")
    plt.grid(True)

    plt.savefig(
        RESULTS_DIR / "modularity.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("\nЕксперименти завершено!")
    print("Результати: results/experiment_results.csv")
    print("Графік часу: results/execution_time.png")
    print("Графік модульності: results/modularity.png")


if __name__ == "__main__":
    run_experiments()
