"""The three headline trends in one figure, for the top of the README.

    python -m clbib.overview

Reads only versioned tables (results/growth_by_year.csv, subarea_by_year.csv
and collab_by_year.csv), so it runs without the processed data.
Figure: figures/overview.png
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import polars as pl  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402

from . import config as C  # noqa: E402

YEARS = (2018, 2026)
RED, BLUE, GREY = "#c8553d", "#2b5d7d", "#9db4c0"


def load() -> pl.DataFrame:
    """One row per year: focused works, PEFT/LLM share, China and US shares."""
    growth = pl.read_csv(C.RESULTS / "growth_by_year.csv").select("first_year", "focused", "partial_year")
    tags = pl.read_csv(C.RESULTS / "subarea_by_year.csv").select("first_year", "peft_llm")
    who = pl.read_csv(C.RESULTS / "collab_by_year.csv").select("first_year", "with_CN", "with_US")
    return (growth.join(tags, on="first_year").join(who, on="first_year")
            .filter(pl.col("first_year").is_between(*YEARS)).sort("first_year"))


def line(ax: plt.Axes, d: pl.DataFrame, col: str, color: str, label: str, dy: int) -> None:
    """A line labelled at its first and last points, so no legend is needed."""
    x, y = d["first_year"].to_list(), d[col].to_list()
    ax.plot(x, y, color=color, lw=2.6, marker="o", ms=4.5)
    ax.annotate(f"{y[0]:.0%}", (x[0], y[0]), xytext=(0, dy), textcoords="offset points",
                ha="center", va="center", color=color, fontsize=10)
    ax.annotate(f"{label}\n{y[-1]:.0%}", (x[-1], y[-1]), xytext=(9, 0), textcoords="offset points",
                ha="left", va="center", color=color, fontsize=11, fontweight="bold")


def figure(d: pl.DataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), dpi=150)
    x = d["first_year"].to_list()

    ax = axes[0]
    colors = [GREY if partial else BLUE for partial in d["partial_year"]]
    bars = ax.bar(x, d["focused"].to_list(), color=colors, width=0.75)
    ax.bar_label(bars, labels=[f"{v:,}" for v in d["focused"]], fontsize=9, padding=2)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_title("The field took off", loc="left", fontsize=14, fontweight="bold", pad=24)
    ax.text(0, 1.03, "new continual learning papers per year", transform=ax.transAxes, color="#555", fontsize=10)

    ax = axes[1]
    line(ax, d, "peft_llm", RED, "LLM /\nPEFT", 13)
    ax.set_title("It moved to LLMs and pre-trained models", loc="left", fontsize=14, fontweight="bold", pad=24)
    ax.text(0, 1.03, "share of papers", transform=ax.transAxes, color="#555", fontsize=10)

    ax = axes[2]
    line(ax, d, "with_CN", RED, "China", -13)
    line(ax, d, "with_US", BLUE, "US", 13)
    ax.set_title("China overtook the US", loc="left", fontsize=14, fontweight="bold", pad=24)
    ax.text(0, 1.03, "share of papers with a known country", transform=ax.transAxes, color="#555", fontsize=10)

    for ax in axes[1:]:
        ax.set_ylim(0, 0.65)
        ax.set_xlim(YEARS[0] - 0.5, YEARS[1] + 1.9)
        ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xticks(x[::2])
    fig.text(0.01, 0.015, "Source: OpenAlex, snapshot of 2026-10-19 (2026 is a partial year). "
             "github.com/ArthurFachel/cl-bibliometrics", color="#777", fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 1), w_pad=2.5)
    C.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(C.FIGURES / "overview.png")
    plt.close(fig)


def main() -> None:
    figure(load())


if __name__ == "__main__":
    main()
