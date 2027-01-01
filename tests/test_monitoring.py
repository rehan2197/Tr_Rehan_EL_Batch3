import json

import pandas as pd

from src import monitor


def test_run_monitoring_reports_no_data(tmp_path, monkeypatch):
    class EmptyResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"tickets": []}

    reference_path = tmp_path / "reference.csv"
    pd.DataFrame({
        "text_length": [10.0],
        "word_count": [2.0],
        "queue": ["Support"],
    }).to_csv(reference_path, index=False)
    report_dir = tmp_path / "reports"

    monkeypatch.setattr(monitor, "REFERENCE_PATH", str(reference_path))
    monkeypatch.setattr(monitor, "REPORT_DIR", str(report_dir))
    monkeypatch.setattr(
        monitor.requests,
        "get",
        lambda *args, **kwargs: EmptyResponse(),
    )

    result = monitor.run_monitoring()

    assert result["status"] == "NO DATA"
    assert result["reference_records"] == 1
    assert result["current_records"] == 0
    assert result["features"] == []

    report_files = list(report_dir.glob("monitoring_status_*.json"))
    assert len(report_files) == 1
    assert json.loads(report_files[0].read_text()) == result
