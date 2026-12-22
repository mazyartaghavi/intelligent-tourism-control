"""Quarterly backtest of seasonal visit forecasts with two calibration schedules."""
import argparse
import csv
from math import ceil
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
PARKS = ("ACAD", "SHEN", "GRSM")
FIRST = 12 * (2019 - 2010)
TEST = 12 * (2022 - 2010)


def month(i):
    return f"{2010 + i // 12}-{1 + i % 12:02d}"


def load_panel():
    path = ROOT / "data/processed/nps-recreation-visits-2010-2025.csv"
    with path.open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    dates = [(int(r["year"]), int(r["month"])) for r in rows]
    if dates != [(2010 + i // 12, i % 12 + 1) for i in range(192)]:
        raise ValueError("Expected consecutive months from January 2010 to December 2025")
    panel = {park: [int(r[park]) for r in rows] for park in PARKS}
    if any(min(values) < 0 for values in panel.values()):
        raise ValueError("Negative visit count")
    return panel


def predict(history, origin, rolling):
    """History ends two months before the first target (zero-based indices)."""
    if len(history) != origin - 1 or origin < FIRST or origin % 3:
        raise ValueError("Invalid quarter or information cutoff")
    end = len(history) if rolling else FIRST - 1
    errors = sorted(abs(history[i] - history[i - 12]) for i in range(end - 36, end))
    radius = errors[ceil(0.9 * (len(errors) + 1)) - 1]
    for i in range(origin, origin + 3):
        point = history[i - 12]
        yield point, max(0, point - radius), point + radius, month(end - 1)


def score(y, lo, hi):
    return hi - lo + 20 * max(lo - y, y - hi, 0)


def backtest(panel):
    for park, values in panel.items():
        for origin in range(FIRST, len(values), 3):
            for mode in ("fixed", "rolling"):
                forecasts = predict(values[:origin - 1], origin, mode == "rolling")
                for h, (point, lo, hi, cutoff) in enumerate(forecasts):
                    i = origin + h
                    y = values[i]
                    yield dict(period="2019-21" if i < TEST else "2022-25", park=park,
                               method=mode, origin=month(origin), target=month(i),
                               calibration_end=cutoff, forecast=point, lower=lo, upper=hi,
                               observed=y, covered=int(lo <= y <= hi), width=hi - lo,
                               interval_score=score(y, lo, hi))


def summarize(rows):
    for period in ("2019-21", "2022-25"):
        for park in ("All", *PARKS):
            for mode in ("fixed", "rolling"):
                group = [r for r in rows if r["period"] == period and r["method"] == mode
                         and park in ("All", r["park"])]
                hits = sum(r["covered"] for r in group)
                yield dict(period=period, park=park, method=mode, n=len(group), hits=hits,
                           coverage_pct=round(100 * hits / len(group), 2),
                           mean_width=round(mean(r["width"] for r in group), 2),
                           mean_score=round(mean(r["interval_score"] for r in group), 2))


def figure(summary):
    """Draw paired coverage and width on separate zero-based axes."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 336" role="img">',
             '<title>Coverage and mean interval width by park, 2022–2025</title>',
             '<rect width="960" height="336" fill="#f6f8fa"/>',
             '<g font-family="Arial, sans-serif" fill="#172b40" font-size="16">']
    def label(x, y, value, size=16, weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{value}</text>')

    label(22, 33, "Monthly visit predictions  /  2022–2025", 22, 700)
    for j, (name, color) in enumerate(zip(("Fixed", "Rolling"), ("#34558b", "#007e73"))):
        x = 700 + 110 * j
        parts.append(f'<rect x="{x}" y="18" width="16" height="16" fill="{color}"/>')
        label(x + 23, 32, name)
    label(214, 73, "Coverage  ·  target 90%", 17, 700)
    label(595, 73, "Mean width  ·  visits", 17, 700)
    for i, park in enumerate(("All", *PARKS)):
        y = 90 + i * 61
        label(22, y + 25, ["All parks", "Acadia", "Shenandoah", "Great Smoky Mtns."][i], 16, 600)
        rows = [r for r in summary if r["period"] == "2022-25" and r["park"] == park]
        for j, row in enumerate(rows):
            top = y + j * 21
            color = ("#34558b", "#007e73")[j]
            for x, w, value in ((214, 2.6 * row["coverage_pct"], f'{row["coverage_pct"]:.1f}%'),
                                (595, row["mean_width"] / 3000, f'{row["mean_width"]:,.0f}')):
                parts.append(f'<rect x="{x}" y="{top}" width="{w:.2f}" height="15" fill="{color}"/>')
                label(x + w + 7, top + 13, value, 15)
    parts.append('<path d="M448 81V317" stroke="#ad5b12" stroke-width="2" stroke-dasharray="4 3"/>')
    return "\n".join(parts + ["</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    rows = list(backtest(load_panel()))
    summary = list(summarize(rows))
    (out / "coverage.svg").write_text(figure(summary), encoding="utf-8", newline="\n")
    for name, records in (("predictions", rows), ("summary", summary)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    main()
