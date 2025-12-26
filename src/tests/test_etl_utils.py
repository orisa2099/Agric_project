import os
import json
import pandas as pd
import tempfile
from datetime import datetime

# Import the module under test
import monitoring.etl_utils as utils


def test_list_raw_files_finds_json_files(monkeypatch):
    """
    Ensure list_raw_files discovers JSON files correctly.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        raw_base = os.path.join(tmpdir, "raw")
        sensor = "vegetation"
        date = "2025-12-12"

        file_dir = os.path.join(raw_base, sensor, date)
        os.makedirs(file_dir)

        f1 = os.path.join(file_dir, "a.json")
        f2 = os.path.join(file_dir, "b.json")
        f3 = os.path.join(file_dir, "ignore.txt")

        for f in [f1, f2]:
            with open(f, "w") as fh:
                json.dump({"x": 1}, fh)

        open(f3, "w").close()

        monkeypatch.setattr(utils, "RAW_BASE", raw_base)

        files = utils.list_raw_files(sensor)

        assert len(files) == 2
        assert f1 in files
        assert f2 in files


def test_load_json_file():
    """
    Ensure JSON files are loaded correctly.
    """
    with tempfile.NamedTemporaryFile(mode="w+", suffix=".json", delete=False) as f:
        json.dump({"temp": 30}, f)
        f.flush()
        data = utils.load_json_file(f.name)

    assert data["temp"] == 30


def test_save_processed_df_creates_csv(monkeypatch):
    """
    Ensure processed DataFrame is written to the correct directory.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        processed_base = os.path.join(tmpdir, "processed")
        monkeypatch.setattr(utils, "PROCESSED_BASE", processed_base)

        df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        sensor = "soil"
        date = "2025-12-12"

        out_path = utils.save_processed_df(df, sensor, date)

        assert os.path.exists(out_path)
        loaded = pd.read_csv(out_path)
        assert len(loaded) == 2


def test_archive_raw_file_moves_file():
    """
    Ensure raw file is moved into archive folder.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        file_dir = os.path.join(tmpdir, "2025-12-12")
        os.makedirs(file_dir)

        raw_file = os.path.join(file_dir, "data.json")
        with open(raw_file, "w") as f:
            json.dump({"x": 1}, f)

        archived = utils.archive_raw_file(raw_file)

        assert not os.path.exists(raw_file)
        assert os.path.exists(archived)
        assert "archive" in archived


def test_ensure_dir_idempotent():
    """
    ensure_dir should not fail if directory already exists.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        utils.ensure_dir(tmpdir)
        utils.ensure_dir(tmpdir)  # should not raise
