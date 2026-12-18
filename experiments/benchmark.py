"""So sánh hai chế độ Backtracking có giới hạn thời gian và số nút với nhiều lượt chạy Bat rời rạc."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.benchmark.runner import run_case
from src.benchmark.exporter import export_results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datasets", nargs="*", type=Path)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--timeout", type=float, default=1)
    parser.add_argument("--node-limit", type=int, default=100000)
    parser.add_argument("--n-bats", type=int, default=20)
    parser.add_argument("--max-iter", type=int, default=100)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "benchmark")
    args = parser.parse_args()
    paths = args.datasets or [ROOT / "data" / "vietnam.json"]
    rows, summaries = [], []
    for path in paths:
        runs, summary = run_case(path, args.repeats, args.timeout, args.node_limit, args.n_bats, args.max_iter)
        rows.extend(runs)
        summaries.append(summary)
    settings = vars(args) | {"datasets": [str(path) for path in paths], "output": str(args.output)}
    export_results(args.output, rows, summaries, settings)
    print(f"Exported {len(rows)} runs for {len(paths)} datasets to {args.output}")


if __name__ == "__main__":
    main()
