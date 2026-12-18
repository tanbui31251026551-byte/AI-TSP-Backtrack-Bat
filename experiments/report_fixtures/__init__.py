"""Tạo lại dữ liệu dùng trong báo cáo và kiểm thử ở thư mục tạm, tách riêng khỏi dữ liệu mẫu của ứng dụng."""
from contextlib import contextmanager
import json
from pathlib import Path
import tempfile

from experiments.report_fixtures.create_city_example import create_example
from experiments.report_fixtures.generate_datasets import generate_all


@contextmanager
def temporary_report_datasets():
    with tempfile.TemporaryDirectory(prefix="tsp-report-fixtures-") as temporary:
        directory = Path(temporary)
        generate_all(directory)
        (directory / "vietnam_city_visit.json").write_text(json.dumps(create_example(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        yield directory
