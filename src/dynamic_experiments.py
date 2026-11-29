
import networkx as nx
import pandas as pd
import random
import time

from pathlib import Path
from community_tracking import detect_dynamic_events


# Папка для збереження результатів
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


def generate_graph(nodes_per_community, communities_count=10):
    """
    Створює соціальний граф із заданою кількістю вершин.
    """
    return nx.planted_partition_graph(
        l=nodes_per_community,
        k=communities_count,
        p_in=0.3,
        p_out=0.01,
        seed=42
    )


def modify_graph(graph, change_ratio=0.03, seed=42):
    """
    Імітує зміну соціальних зв'язків:
    видаляє частину ребер і додає нові.
    """
    modified_graph = graph.copy()
    rng = random.Random(seed)

    changes_count = max(
        1,
        int(graph.number_of_edges() * change_ratio)
    )

    # Видаляємо випадкові ребра
    edges_to_remove = rng.sample(
        list(modified_graph.edges()),
        min(changes_count, modified_graph.number_of_edges())
    )

    modified_graph.remove_edges_from(edges_to_remove)

    # Додаємо нові ребра
    possible_edges = list(nx.non_edges(modified_graph))

    edges_to_add = rng.sample(
        possible_edges,
        min(changes_count, len(possible_edges))
    )

    modified_graph.add_edges_from(edges_to_add)

    return modified_graph, len(edges_to_remove), len(edges_to_add)


def detect_louvain_communities(graph):
    """
    Виявляє спільноти за допомогою алгоритму Louvain.
    """
    return nx.community.louvain_communities(
        graph,
        seed=42
    )


def run_dynamic_experiments():

    graph_sizes = [100, 500, 1000]

    results = []

    # Типи динамічних подій
    event_types = [
        "CONTINUED",
        "NEW",
        "DISAPPEARED",
        "SPLIT",
        "MERGE"
    ]

    for size in graph_sizes:

        print("\n" + "=" * 50)
        print(f"Динамічний експеримент: {size} вершин")
        print("=" * 50)

        # 1. Створення початкового графа
        nodes_per_community = size // 10

        graph_old = generate_graph(nodes_per_community)

        # 2. Виявлення початкових спільнот
        start_time = time.perf_counter()

        old_communities = detect_louvain_communities(graph_old)

        # 3. Зміна соціальних зв'язків
        graph_new, removed, added = modify_graph(
            graph_old,
            change_ratio=0.03,
            seed=42 + size
        )

        # 4. Повторне виявлення спільнот
        new_communities = detect_louvain_communities(graph_new)

        # 5. Відстеження динамічних подій
        similarities, events = detect_dynamic_events(
            old_communities,
            new_communities,
            threshold=0.15
        )

        # 6. Збереження повної матриці Жаккара
        similarity_rows = []

        for item in similarities:
            similarity_rows.append({
                "vertices": size,
                "old_community": item["old_community"],
                "new_community": item["new_community"],
                "jaccard": item["jaccard"]
            })

        similarity_df = pd.DataFrame(similarity_rows)

        similarity_file = (
            RESULTS_DIR / f"jaccard_matrix_{size}.csv"
        )

        similarity_df.to_csv(
            similarity_file,
            index=False,
            encoding="utf-8-sig"
        )

        print(
            f"\nМатрицю Жаккара збережено: "
            f"{similarity_file.name}"
        )

        # 7. Вимірювання часу аналізу
        end_time = time.perf_counter()

        execution_time = end_time - start_time

        # 8. Підрахунок типів подій
        event_counts = {
            event_type: sum(
                1 for event in events
                if event["event"] == event_type
            )
            for event_type in event_types
        }

        # 9. Формування результатів
        result = {
            "vertices": size,
            "edges_before": graph_old.number_of_edges(),
            "edges_after": graph_new.number_of_edges(),
            "removed_edges": removed,
            "added_edges": added,
            "old_communities": len(old_communities),
            "new_communities": len(new_communities),
            "execution_time": execution_time,
            **event_counts
        }

        results.append(result)

        # 10. Виведення результатів
        print(f"Вершин: {size}")
        print(f"Ребер до змін: {result['edges_before']}")
        print(f"Ребер після змін: {result['edges_after']}")
        print(f"Видалено ребер: {removed}")
        print(f"Додано ребер: {added}")

        print(f"Спільнот до змін: {len(old_communities)}")
        print(f"Спільнот після змін: {len(new_communities)}")

        print("\nВиявлені динамічні події:")

        for event_type, count in event_counts.items():
            print(f"{event_type}: {count}")

        print(
            f"\nЧас аналізу: {execution_time:.6f} секунд"
        )

    # 11. Збереження загальної таблиці результатів
    df = pd.DataFrame(results)

    output_file = (
        RESULTS_DIR / "dynamic_experiment_results.csv"
    )

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n" + "=" * 50)
    print("ДИНАМІЧНІ ЕКСПЕРИМЕНТИ ЗАВЕРШЕНО!")
    print("=" * 50)

    print("\nПідсумкова таблиця:")
    print(df.to_string(index=False))

    print(
        "\nРезультати збережено у файлі:"
        "\nresults/dynamic_experiment_results.csv"
    )


if __name__ == "__main__":
    run_dynamic_experiments()
