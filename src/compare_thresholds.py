
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Шлях до папки з результатами
BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"

# Завантаження результатів експериментів
file_015 = RESULTS_DIR / "dynamic_experiment_results.csv"
file_030 = RESULTS_DIR / "dynamic_experiment_results_0.30.csv"

df_015 = pd.read_csv(file_015)
df_030 = pd.read_csv(file_030)

# Показники для порівняння
events = [
    "CONTINUED",
    "NEW",
    "DISAPPEARED",
    "SPLIT",
    "MERGE"
]

# Об'єднання результатів
comparison = pd.DataFrame({
    "vertices": df_015["vertices"],
    "threshold_015": 0.15,
    "threshold_030": 0.30
})

for event in events:
    comparison[event + "_015"] = df_015[event]
    comparison[event + "_030"] = df_030[event]

# Побудова графіка для кожного типу подій
for event in events:

    plt.figure(figsize=(9, 5))

    x = range(len(comparison))
    width = 0.35

    plt.bar(
        [i - width / 2 for i in x],
        comparison[event + "_015"],
        width,
        label="Поріг 0.15"
    )

    plt.bar(
        [i + width / 2 for i in x],
        comparison[event + "_030"],
        width,
        label="Поріг 0.30"
    )

    plt.xticks(
        list(x),
        comparison["vertices"]
    )

    plt.xlabel("Кількість вершин графа")
    plt.ylabel("Кількість подій")
    plt.title(f"Порівняння події {event}")
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    output = RESULTS_DIR / f"comparison_{event.lower()}.png"

    plt.savefig(output, dpi=300)
    plt.close()

    print(f"Збережено: {output.name}")

print("\nПОРІВНЯННЯ ЗАВЕРШЕНО!")
