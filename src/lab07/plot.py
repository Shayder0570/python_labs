import csv
from pathlib import Path

import matplotlib.pyplot as plt


def plot_sorts():
    results = {}
    with open("data/lab07/bench.csv", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["task"] == "sort":
                name = row["impl"]
                if name not in results:
                    results[name] = []
                results[name].append((int(row["n"]), row["seconds"]))

    fig, ax = plt.subplots(figsize=(8, 5))
    stopped = False
    for name, values in results.items():
        sizes = []
        times = []
        limits = []
        for n, seconds in values:
            if seconds.startswith(">"):
                limits.append((n, float(seconds[1:])))
            else:
                sizes.append(n)
                times.append(float(seconds))
        line, = ax.plot(sizes, times, marker="o", label=name)
        for n, limit in limits:
            ax.scatter(n, limit, marker="^", color=line.get_color(), zorder=3)
            stopped = True

    if stopped:
        ax.scatter([], [], marker="^", color="gray", label="остановлено на лимите")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([1000, 10000, 100000], ["1 000", "10 000", "100 000"])
    ax.minorticks_off()
    ax.grid(alpha=0.3)
    ax.set_title("Сколько времени занимают сортировки")
    ax.set_xlabel("Количество чисел")
    ax.set_ylabel("Время, с")
    ax.legend(fontsize=9)
    fig.tight_layout()
    folder = Path("images/lab07")
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / "sort_times.png", dpi=160)


if __name__ == "__main__":
    plot_sorts()
