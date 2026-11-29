
import networkx as nx
import matplotlib.pyplot as plt
from pathlib import Path

# Папка для збереження результатів
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)


def create_graph_snapshots():
    """
    Створює часові зрізи соціального графа.

    G1 — початковий стан.
    G2 — додавання користувачів.
    G3 — видалення частини зв'язків.
    G4 — відновлення зв'язків та подальше зростання.
    """

    # Імпортуємо початковий граф із першого модуля
    from dynamic_communities import create_social_graph

    # G1: початковий соціальний граф
    G1 = create_social_graph()

    # G2: додаємо нових користувачів
    G2 = G1.copy()

    G2.add_edges_from([
        ("User3", "User9"),
        ("User4", "User9"),
        ("User7", "User10"),
        ("User8", "User10")
    ])

    # G3: змінюємо структуру мережі
    G3 = G2.copy()

    # Видаляємо зв'язок між двома початковими групами
    G3.remove_edge("User4", "User5")

    # Додаємо нові взаємодії
    G3.add_edges_from([
        ("User9", "User10"),
        ("User2", "User9")
    ])

    # G4: подальший розвиток соціальної мережі
    G4 = G3.copy()

    # Додаємо ще двох користувачів
    G4.add_edges_from([
        ("User11", "User9"),
        ("User11", "User10"),
        ("User12", "User11"),
        ("User12", "User8")
    ])

    # Відновлюємо зв'язок між початковими групами
    G4.add_edge("User4", "User5")

    # Повертаємо всі часові зрізи
    return {
        "G1": G1,
        "G2": G2,
        "G3": G3,
        "G4": G4
    }


def compare_snapshots(previous_graph, current_graph):
    """
    Порівнює два часові зрізи соціальної мережі.
    """

    old_nodes = set(previous_graph.nodes())
    new_nodes = set(current_graph.nodes())

    old_edges = {
        frozenset(edge)
        for edge in previous_graph.edges()
    }

    new_edges = {
        frozenset(edge)
        for edge in current_graph.edges()
    }

    added_nodes = new_nodes - old_nodes
    removed_nodes = old_nodes - new_nodes

    added_edges = new_edges - old_edges
    removed_edges = old_edges - new_edges

    print("Нові користувачі:", sorted(added_nodes))
    print("Видалені користувачі:", sorted(removed_nodes))
    print("Додані зв'язки:", len(added_edges))
    print("Видалені зв'язки:", len(removed_edges))



def visualize_snapshots(snapshots):
    """
    Створює та зберігає зображення
    всіх часових зрізів соціального графа.
    """

    # Спільне розташування вершин для всіх графів
    combined_graph = nx.compose_all(list(snapshots.values()))

    positions = nx.spring_layout(
        combined_graph,
        seed=42
    )

    # Послідовно обробляємо кожен часовий зріз
    for name, graph in snapshots.items():

        plt.figure(figsize=(10, 7))

        nx.draw_networkx(
            graph,
            positions,
            with_labels=True,
            node_color="skyblue",
            node_size=1400,
            font_size=9,
            font_weight="bold",
            edge_color="gray",
            width=1.5
        )

        plt.title(f"Еволюція соціального графа: {name}")
        plt.axis("off")
        plt.tight_layout()

        # Зберігаємо зображення
        file_path = RESULTS_DIR / f"{name}.png"

        plt.savefig(file_path, dpi=300)

        print(f"Збережено зображення: {file_path}")

        # Закриваємо поточний графік
        plt.close()

    print("Усі чотири зображення успішно створено!")



def main():

    print("=== ДОСЛІДЖЕННЯ ЕВОЛЮЦІЇ СОЦІАЛЬНОГО ГРАФА ===")

    # Створюємо часові зрізи
    snapshots = create_graph_snapshots()

    # Виводимо характеристики кожного графа
    for name, graph in snapshots.items():

        print(f"\n--- {name} ---")
        print("Кількість користувачів:", graph.number_of_nodes())
        print("Кількість зв'язків:", graph.number_of_edges())

    # Порівнюємо сусідні часові зрізи
    print("\n=== ПОРІВНЯННЯ ЧАСОВИХ ЗРІЗІВ ===")

    names = list(snapshots.keys())

    for i in range(len(names) - 1):

        print(f"\n{name if False else names[i]} -> {names[i + 1]}")

        compare_snapshots(
            snapshots[names[i]],
            snapshots[names[i + 1]]
        )

    # Будуємо графічні зображення
    visualize_snapshots(snapshots)

    print("\nУсі графи успішно створено!")
    print("Зображення збережено у папці results.")


if __name__ == "__main__":
    main()
