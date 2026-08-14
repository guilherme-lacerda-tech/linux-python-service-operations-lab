from __future__ import annotations

import tempfile

from linux_python_service_ops_lab.checks import check_data_dir
from linux_python_service_ops_lab.config import Settings


def test_data_dir_check_is_optional_by_default(tmp_path):
    settings = Settings(data_dir=tmp_path / "missing", require_writable_data_dir=False)

    result = check_data_dir(settings)

    assert result.ok is True
    assert "not required" in result.details


def test_data_dir_check_rejects_file_path(tmp_path):
    file_path = tmp_path / "not-a-dir"
    file_path.write_text("content", encoding="utf-8")
    settings = Settings(data_dir=file_path, require_writable_data_dir=True)

    result = check_data_dir(settings)

    assert result.ok is False
    assert "not a directory" in result.details


def test_data_dir_check_reports_write_failure(monkeypatch, tmp_path):
    def raise_permission_error(*_args, **_kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(tempfile, "NamedTemporaryFile", raise_permission_error)
    settings = Settings(data_dir=tmp_path, require_writable_data_dir=True)

    result = check_data_dir(settings)

    assert result.ok is False
    assert "not writable" in result.details
