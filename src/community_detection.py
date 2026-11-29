
import networkx as nx
import matplotlib.pyplot as plt

from pathlib import Path

# Папка для збереження результатів
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)


def detect_communities(graph):
    """
    Виявляє спільноти в соціальному графі
    за допомогою алгоритму Louvain.
    """

    communities = nx.community.louvain_communities(
        graph,
        seed=42
    )

    return communities


def print_communities(communities, graph_name):
    """
    Виводить знайдені спільноти в термінал.
    """

    print(f"\n=== СПІЛЬНОТИ У ГРАФІ {graph_name} ===")

    for index, community in enumerate(communities, start=1):

        print(f"\nСпільнота {index}:")

        print("Користувачі:", sorted(community))

        print("Кількість користувачів:", len(community))


def calculate_modularity(graph, communities):
    """
    Обчислює модульність знайденого поділу.
    """

    if graph.number_of_edges() == 0:
        return 0.0

    return nx.community.modularity(
        graph,
        communities
    )


def visualize_communities(graph, communities, graph_name):
    """
    Відображає знайдені спільноти
    різними кольорами.
    """

    plt.figure(figsize=(10, 7))

    # Визначаємо розташування вершин
    pos = nx.spring_layout(graph, seed=42)

    # Призначаємо кожній спільноті окремий колір
    colors = plt.cm.tab10.colors

    for index, community in enumerate(communities):

        nx.draw_networkx_nodes(
            graph,
            pos,
            nodelist=list(community),
            node_color=[colors[index % len(colors)]],
            node_size=1500
        )

    # Малюємо зв'язки
    nx.draw_networkx_edges(
        graph,
        pos,
        edge_color="gray",
        width=1.5
    )

    # Додаємо назви користувачів
    nx.draw_networkx_labels(
        graph,
        pos,
        font_size=9,
        font_weight="bold"
    )

    plt.title(f"Виявлення спільнот: {graph_name}")
    plt.axis("off")
    plt.tight_layout()

    # Зберігаємо зображення
    file_path = RESULTS_DIR / f"communities_{graph_name}.png"

    plt.savefig(file_path, dpi=300)

    print(f"Зображення збережено: {file_path}")

    plt.close()


def main():

    print("=== ВИЯВЛЕННЯ ДИНАМІЧНИХ СПІЛЬНОТ ===")

    # Імпортуємо часові зрізи
    from graph_evolution import create_graph_snapshots

    snapshots = create_graph_snapshots()

    # Обробляємо кожен граф окремо
    for graph_name, graph in snapshots.items():

        print(f"\n\nАналіз графа {graph_name}")

        # Знаходимо спільноти
        communities = detect_communities(graph)

        # Виводимо результати
        print_communities(communities, graph_name)

        # Обчислюємо модульність
        modularity = calculate_modularity(
            graph,
            communities
        )

        print(f"\nМодульність: {modularity:.4f}")

        # Створюємо візуалізацію
        visualize_communities(
            graph,
            communities,
            graph_name
        )

    print("\nАналіз усіх часових зрізів завершено!")


if __name__ == "__main__":
    main()
