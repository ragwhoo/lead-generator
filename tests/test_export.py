import json
import csv
import os
import tempfile
import pytest
from models import BusinessResult
from utils.export import save_to_json, save_to_csv


class TestExport:
    @pytest.fixture
    def sample_results(self):
        return [
            BusinessResult(
                name="Biz A",
                phone="555-0001",
                website="https://a.com",
                address="1 A St",
                rating=4.0,
                review_count=50,
            ),
            BusinessResult(
                name="Biz B",
                phone="555-0002",
                website="https://b.com",
                address="2 B St",
                rating=3.5,
                review_count=20,
            ),
        ]

    def test_save_to_json(self, sample_results):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            path = f.name
        try:
            save_to_json(sample_results, path)
            with open(path, "r") as f:
                data = json.load(f)
            assert len(data) == 2
            assert data[0]["name"] == "Biz A"
        finally:
            os.unlink(path)

    def test_save_to_csv(self, sample_results):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            path = f.name
        try:
            save_to_csv(sample_results, path)
            with open(path, "r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            assert len(rows) == 2
            assert rows[0]["name"] == "Biz A"
        finally:
            os.unlink(path)

    def test_save_to_json_empty(self):
        path = os.path.join(tempfile.gettempdir(), "test_empty.json")
        try:
            save_to_json([], path)
            with open(path, "r") as f:
                assert json.load(f) == []
        finally:
            os.unlink(path)

    def test_save_to_csv_empty(self):
        path = os.path.join(tempfile.gettempdir(), "test_empty.csv")
        try:
            save_to_csv([], path)
            with open(path, "r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            assert len(rows) == 0
            assert reader.fieldnames is not None
        finally:
            if os.path.exists(path):
                os.unlink(path)
