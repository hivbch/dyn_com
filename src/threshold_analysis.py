
import pandas as pd
from pathlib import Path


# Папка з результатами
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"

# Завантаження матриці Жаккара
input_file = RESULTS_DIR / "jaccard_matrix_1000.csv"

df = pd.read_csv(input_file)

# Пороги для порівняння
thresholds = [0.10, 0.15, 0.20, 0.30]

results = []

print("\nАНАЛІЗ ПОРОГІВ ЖАККАРА")
print("=" * 45)

for threshold in thresholds:

    # Залишаємо пари, які досягають порога
    matches = df[df["jaccard"] >= threshold]

    old_matched = set(matches["old_community"])
    new_matched = set(matches["new_community"])

    old_total = df["old_community"].nunique()
    new_total = df["new_community"].nunique()

    continued = 0
    split = 0
    merge = 0

    # Підрахунок відповідностей для старих груп
    old_counts = matches.groupby(
        "old_community"
    )["new_community"].nunique()

    # Підрахунок відповідностей для нових груп
    new_counts = matches.groupby(
        "new_community"
    )["old_community"].nunique()

    for old_id, count in old_counts.items():

        if count > 1:
            split += 1

    for new_id, count in new_counts.items():

        if count > 1:
            merge += 1

    # Взаємні відповідності один-до-одного
    for old_id, new_id in zip(
        matches["old_community"],
        matches["new_community"]
    ):

        old_count = old_counts.get(old_id, 0)
        new_count = new_counts.get(new_id, 0)

        if old_count == 1 and new_count == 1:
            continued += 1

    new_events = new_total - len(new_matched)
    disappeared_events = old_total - len(old_matched)

    result = {
        "threshold": threshold,
        "CONTINUED": continued,
        "NEW": new_events,
        "DISAPPEARED": disappeared_events,
        "SPLIT": split,
        "MERGE": merge,
        "matched_pairs": len(matches)
    }

    results.append(result)

    print(f"\nПоріг: {threshold}")
    print(f"Продовження: {continued}")
    print(f"Нові спільноти: {new_events}")
    print(f"Зниклі спільноти: {disappeared_events}")
    print(f"Розділення: {split}")
    print(f"Об'єднання: {merge}")
    print(f"Відповідностей: {len(matches)}")


# Збереження результатів
result_df = pd.DataFrame(results)

output_file = RESULTS_DIR / "threshold_analysis.csv"

result_df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 45)
print("АНАЛІЗ ЗАВЕРШЕНО!")
print("Результати: results/threshold_analysis.csv")
