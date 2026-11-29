
import networkx as nx
import pandas as pd
from pathlib import Path

from community_detection import detect_communities
from graph_evolution import create_graph_snapshots


# Шлях до папки з результатами
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


# 1. Обчислення коефіцієнта Жаккара
def jaccard_similarity(community_a, community_b):
    set_a = set(community_a)
    set_b = set(community_b)

    union = set_a | set_b

    if not union:
        return 0.0

    intersection = set_a & set_b

    return len(intersection) / len(union)


# 2. Порівняння старих і нових спільнот
def compare_communities(old_communities, new_communities):
    similarities = []

    for old_id, old_community in enumerate(old_communities, start=1):
        for new_id, new_community in enumerate(new_communities, start=1):

            similarity = jaccard_similarity(
                old_community,
                new_community
            )

            similarities.append({
                "old_community": old_id,
                "new_community": new_id,
                "jaccard": similarity
            })

    return similarities


# 3. Визначення динамічних подій
def detect_dynamic_events(
    old_communities,
    new_communities,
    threshold=0.3
):
    similarities = compare_communities(
        old_communities,
        new_communities
    )

    events = []

    # Для кожної старої спільноти знаходимо нові
    # спільноти, з якими вона має достатню схожість
    old_matches = {
        i: [
            item["new_community"]
            for item in similarities
            if item["old_community"] == i
            and item["jaccard"] >= threshold
        ]
        for i in range(1, len(old_communities) + 1)
    }

    # Для кожної нової спільноти знаходимо старі
    # спільноти, з якими вона має достатню схожість
    new_matches = {
        j: [
            item["old_community"]
            for item in similarities
            if item["new_community"] == j
            and item["jaccard"] >= threshold
        ]
        for j in range(1, len(new_communities) + 1)
    }

    # Виявлення продовження, розділення та зникнення
    for old_id, matched_new in old_matches.items():

        if len(matched_new) == 0:
            events.append({
                "event": "DISAPPEARED",
                "old_community": old_id,
                "new_community": None
            })

        elif len(matched_new) > 1:
            for new_id in matched_new:
                events.append({
                    "event": "SPLIT",
                    "old_community": old_id,
                    "new_community": new_id
                })

        else:
            new_id = matched_new[0]

            # Продовження фіксуємо лише тоді,
            # коли відповідність взаємна один-до-одного
            if len(new_matches[new_id]) == 1:
                events.append({
                    "event": "CONTINUED",
                    "old_community": old_id,
                    "new_community": new_id
                })

    # Виявлення нових спільнот та об'єднань
    for new_id, matched_old in new_matches.items():

        if len(matched_old) == 0:
            events.append({
                "event": "NEW",
                "old_community": None,
                "new_community": new_id
            })

        elif len(matched_old) > 1:
            events.append({
                "event": "MERGE",
                "old_community": ",".join(
                    map(str, matched_old)
                ),
                "new_community": new_id
            })

    return similarities, events


# 4. Основна функція
def main():

    snapshots = create_graph_snapshots()

    snapshot_names = list(snapshots.keys())

    all_similarity_results = []
    all_event_results = []

    for i in range(len(snapshot_names) - 1):

        old_name = snapshot_names[i]
        new_name = snapshot_names[i + 1]

        old_graph = snapshots[old_name]
        new_graph = snapshots[new_name]

        print(f"\n{'=' * 45}")
        print(f"Аналіз переходу {old_name} -> {new_name}")
        print(f"{'=' * 45}")

        old_communities = detect_communities(old_graph)
        new_communities = detect_communities(new_graph)

        similarities, events = detect_dynamic_events(
            old_communities,
            new_communities,
            threshold=0.3
        )

        # Збереження коефіцієнтів Жаккара
        for item in similarities:
            all_similarity_results.append({
                "transition": f"{old_name}->{new_name}",
                **item
            })

        # Збереження динамічних подій
        for event in events:
            all_event_results.append({
                "transition": f"{old_name}->{new_name}",
                **event
            })

        print("\nКоефіцієнти схожості:")

        for item in similarities:
            print(
                f"Спільнота {item['old_community']} -> "
                f"{item['new_community']}: "
                f"{item['jaccard']:.3f}"
            )

        print("\nВиявлені події:")

        for event in events:
            print(event)

    # Створення таблиць CSV
    similarity_df = pd.DataFrame(all_similarity_results)
    events_df = pd.DataFrame(all_event_results)

    similarity_df.to_csv(
        RESULTS_DIR / "jaccard_results.csv",
        index=False,
        encoding="utf-8-sig"
    )

    events_df.to_csv(
        RESULTS_DIR / "dynamic_events.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nРезультати успішно збережено!")
    print("Файл: results/jaccard_results.csv")
    print("Файл: results/dynamic_events.csv")


if __name__ == "__main__":
    main()
