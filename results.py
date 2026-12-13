import csv
from collections import defaultdict
from pathlib import Path


def summarize(path: Path) -> None:
    groups = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["branch"] != "peer":
                continue
            key = row["family"], row["domain"], int(row["k"])
            task = row["task"]
            if task in groups[key]:
                raise ValueError(f"Повтор задачи {task} для {key}")
            groups[key][task] = int(row["pass"]), float(row["cold"])

    print("Модель, группа, размер, зачёты, изменение цены попытки, изменение цены зачёта")
    for (model, domain, size), tasks in sorted(groups.items()):
        baseline = groups[model, domain, 1]
        if tasks.keys() != baseline.keys():
            raise ValueError(f"Разные наборы задач для {model}, {domain}, {size}")
        scores, costs = zip(*tasks.values())
        base_scores, base_costs = zip(*baseline.values())
        ratio = sum(costs) / sum(base_costs)
        total = sum(scores)
        change = "нет данных"
        if total and sum(base_scores):
            change = f"{ratio * sum(base_scores) / total - 1:+.1%}"
        print(model, domain, size, f"{total}/{len(tasks)}", f"{ratio - 1:+.1%}", change)


if __name__ == "__main__":
    summarize(Path(__file__).with_name("data") / "outcomes.csv")
