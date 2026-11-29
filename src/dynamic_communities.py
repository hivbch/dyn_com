
import networkx as nx
import matplotlib.pyplot as plt


def create_social_graph():
    """
    Створює модель соціальної мережі.

    Вершини графа — користувачі.
    Ребра графа — зв'язки між користувачами.
    """

    # Створюємо порожній неорієнтований граф
    G = nx.Graph()

    # Додаємо користувачів та зв'язки між ними
    G.add_edges_from([
        # Перша група користувачів
        ("User1", "User2"),
        ("User1", "User3"),
        ("User2", "User3"),
        ("User2", "User4"),
        ("User3", "User4"),

        # Друга група користувачів
        ("User5", "User6"),
        ("User5", "User7"),
        ("User6", "User7"),
        ("User6", "User8"),
        ("User7", "User8"),

        # Зв'язок між двома групами
        ("User4", "User5")
    ])

    return G


def visualize_graph(G):
    """
    Відображає соціальний граф.
    """

    plt.figure(figsize=(10, 7))

    # Визначаємо розташування вершин
    pos = nx.spring_layout(G, seed=42)

    # Малюємо граф
    nx.draw_networkx(
        G,
        pos,
        with_labels=True,
        node_color="skyblue",
        node_size=1800,
        font_size=10,
        font_weight="bold",
        edge_color="gray",
        width=1.5
    )

    plt.title("Модель соціальної мережі")
    plt.axis("off")
    plt.tight_layout()

    # Зберігаємо зображення
    plt.savefig("results/social_graph.png", dpi=300)

    # Відображаємо граф
    plt.show()


def main():
    # Створюємо соціальний граф
    G = create_social_graph()

    # Виводимо інформацію про граф
    print("=== СОЦІАЛЬНИЙ ГРАФ ===")
    print(f"Кількість користувачів: {G.number_of_nodes()}")
    print(f"Кількість зв'язків: {G.number_of_edges()}")

    print("\nСписок користувачів:")
    print(list(G.nodes()))

    print("\nСписок зв'язків:")
    print(list(G.edges()))

    # Візуалізуємо граф
    visualize_graph(G)


if __name__ == "__main__":
    main()
