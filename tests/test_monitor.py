from pathlib import Path
from types import SimpleNamespace

import pytest


def test_empty_production_dataset_generates_insufficient_data_report(
    monkeypatch, tmp_path
):
    pytest.importorskip("pandas")
    pytest.importorskip("requests")
    pytest.importorskip("evidently")

    from src import monitor

    response = SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: {"tickets": []},
    )
    monkeypatch.setattr(monitor.requests, "get", lambda *args, **kwargs: response)
    monkeypatch.setattr(
        monitor,
        "REFERENCE_PATH",
        str(Path(__file__).resolve().parents[1] / "reference_monitoring.csv"),
    )
    monkeypatch.setattr(monitor, "REPORT_DIR", str(tmp_path / "reports"))

    result = monitor.run_monitoring()

    assert result["status"] == "INSUFFICIENT DATA"
    assert result["current_records"] == 0
    assert result["drifted_columns"] == 0
    assert result["features"] == []

    report_files = list((tmp_path / "reports").glob("*"))
    assert len(report_files) == 1
    assert report_files[0].name.startswith("monitoring_status_")
