"""Ghi kết quả các lượt chạy ra tệp JSON và CSV để tiện so sánh."""
import csv
import json


def export_results(output, rows, summaries, settings):
    output.mkdir(parents=True, exist_ok=True)
    (output / "runs.json").write_text(json.dumps({"settings": settings, "runs": rows, "summaries": summaries}, indent=2, allow_nan=False), encoding="utf-8")
    fields = ["dataset", "size", "algorithm", "seed", "status", "best_cost", "exec_time", "exact_cost", "gap_percent"]
    for name, values, columns in (("runs.csv", rows, fields), ("summary.csv", summaries, list(summaries[0]))):
        with (output / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(values)

