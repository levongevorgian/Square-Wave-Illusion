"""Regenerate the report-ready N=32 figure from saved analysis results."""
import json

from analyze import ROOT, plot_best_fit


def main():
    summary = json.loads((ROOT / "results" / "data" / "analysis.json").read_text())
    if summary.get("status") != "complete":
        raise ValueError("Complete results/data/analysis.json before rendering the N=32 figure.")
    plot_best_fit(summary)
    print("Wrote results/figures/5_best_fit_N32.png")


if __name__ == "__main__":
    main()
