
import pandas as pd
from pathlib import Path

from community_detection import detect_communities
from graph_evolution import create_graph_snapshots


# Поріг схожості для визначення зв'язку між спільнотами
SIMILARITY_THRESHOLD = 0.3

# Папка для збереження результатів
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def jaccard_similarity(community_a, community_b):
    """
    Обчислює коефіцієнт Жаккара між двома спільнотами.
    """
    intersection = len(community_a & community_b)
    union = len(community_a | community_b)

    if union == 0:
        return 0.0

    return intersection / union


def compare_communities(old_communities, new_communities):
    """
    Порівнює спільноти двох сусідніх часових зрізів.
    Повертає таблицю коефіцієнтів Жаккара.
    """
    results = []

    for old_id, old_community in enumerate(old_communities, start=1):
        for new_id, new_community in enumerate(new_communities, start=1):

            similarity = jaccard_similarity(
                old_community,
                new_community
            )

            results.append({
                "old_community": old_id,
                "new_community": new_id,
                "similarity": round(similarity, 4)
            })

    return results


def detect_dynamic_events(
    old_communities,
    new_communities,
    threshold=SIMILARITY_THRESHOLD
):
    """
    Визначає події динаміки спільнот:
    CONTINUED, NEW, DISAPPEARED, SPLIT, MERGE.
    """

    similarities = compare_communities(
        old_communities,
        new_communities
    )

    # Для кожної старої спільноти зберігаємо
    # список відповідних нових спільнот.
    old_matches = {
        i: [] for i in range(1, len(old_communities) + 1)
    }

    # Для кожної нової спільноти зберігаємо
    # список відповідних старих спільнот.
    new_matches = {
        i: [] for i in range(1, len(new_communities) + 1)
    }

    # Формуємо відповідності за заданим порогом.
    for item in similarities:
        if item["similarity"] >= threshold:
            old_id = item["old_community"]
            new_id = item["new_community"]

            old_matches[old_id].append(new_id)
            new_matches[new_id].append(old_id)

    events = []

    # 1. Аналіз старих спільнот.
    for old_id, matched_new in old_matches.items():

        if len(matched_new) == 0:
            events.append({
                "event": "DISAPPEARED",
                "old_community": old_id,
                "new_community": ""
            })

        elif len(matched_new) > 1:
            events.append({
                "event": "SPLIT",
                "old_community": old_id,
                "new_community": ", ".join(map(str, matched_new))
            })

    # 2. Аналіз нових спільнот.
    for new_id, matched_old in new_matches.items():

        if len(matched_old) == 0:
            events.append({
                "event": "NEW",
                "old_community": "",
                "new_community": new_id
            })

        elif len(matched_old) > 1:
            events.append({
                "event": "MERGE",
                "old_community": ", ".join(map(str, matched_old)),
                "new_community": new_id
            })

    # 3. Виявлення продовження існування спільнот.
    for old_id, matched_new in old_matches.items():

        if len(matched_new) == 1:
            new_id = matched_new[0]

            # Продовження фіксуємо лише тоді,
            # коли відповідність взаємна.
            if len(new_matches[new_id]) == 1:
                events.append({
                    "event": "CONTINUED",
                    "old_community": old_id,
                    "new_community": new_id
                })

    return similarities, events


def sort_communities(communities):
    """
    Сортує спільноти для стабільнішого
    відображення результатів.
    """
    return sorted(
        [set(community) for community in communities],
        key=lambda community: sorted(map(str, community))
    )


def main():

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 55)
    print("ДОСЛІДЖЕННЯ ДИНАМІКИ СОЦІАЛЬНИХ СПІЛЬНОТ")
    print("=" * 55)

    # Отримуємо часові зрізи соціального графа.
    snapshots = create_graph_snapshots()

    community_data = {}

    # Виявляємо спільноти для кожного графа.
    for graph_name, graph in snapshots.items():

        communities = detect_communities(graph)
        communities = sort_communities(communities)

        community_data[graph_name] = communities

        print(f"\n{graph_name}:")
        print(f"Кількість вершин: {graph.number_of_nodes()}")
        print(f"Кількість ребер: {graph.number_of_edges()}")
        print(f"Кількість спільнот: {len(communities)}")

        for community_id, community in enumerate(
            communities, start=1
        ):
            members = sorted(map(str, community))
            print(f"  Спільнота {community_id}: {members}")

    all_similarity_results = []
    all_event_results = []

    graph_names = list(community_data.keys())

    # Порівнюємо кожну пару сусідніх часових зрізів.
    for i in range(len(graph_names) - 1):

        old_name = graph_names[i]
        new_name = graph_names[i + 1]

        old_communities = community_data[old_name]
        new_communities = community_data[new_name]

        transition = f"{old_name}->{new_name}"

        print(f"\n{'-' * 55}")
        print(f"ПЕРЕХІД {transition}")
        print("-" * 55)

        similarities, events = detect_dynamic_events(
            old_communities,
            new_communities
        )

        # Виводимо коефіцієнти Жаккара.
        print("\nКоефіцієнти схожості:")

        for item in similarities:
            print(
                f"Спільнота {item['old_community']} -> "
                f"Спільнота {item['new_community']}: "
                f"{item['similarity']:.2f}"
            )

            all_similarity_results.append({
                "transition": transition,
                **item
            })

        # Виводимо виявлені події.
        print("\nВиявлені динамічні події:")

        for event in events:

            print(
                f"{event['event']}: "
                f"стара спільнота = {event['old_community']}, "
                f"нова спільнота = {event['new_community']}"
            )

            all_event_results.append({
                "transition": transition,
                **event
            })

    # Зберігаємо результати у CSV.
    similarity_columns = [
        "transition",
        "old_community",
        "new_community",
        "similarity"
    ]

    event_columns = [
        "transition",
        "event",
        "old_community",
        "new_community"
    ]

    similarity_df = pd.DataFrame(
        all_similarity_results,
        columns=similarity_columns
    )

    events_df = pd.DataFrame(
        all_event_results,
        columns=event_columns
    )

    similarity_path = RESULTS_DIR / "jaccard_results.csv"
    events_path = RESULTS_DIR / "dynamic_events.csv"

    similarity_df.to_csv(
        similarity_path,
        index=False,
        encoding="utf-8-sig"
    )

    events_df.to_csv(
        events_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n" + "=" * 55)
    print("АНАЛІЗ ЗАВЕРШЕНО")
    print("=" * 55)

    print(f"Результати Жаккара: {similarity_path}")
    print(f"Динамічні події: {events_path}")


if __name__ == "__main__":
    main()
