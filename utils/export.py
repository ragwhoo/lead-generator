import json
import csv
from dataclasses import fields
from typing import List
from models import BusinessResult


def save_to_json(results: List[BusinessResult], filepath: str) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump([r.to_dict() for r in results], f, indent=2, ensure_ascii=False)


def save_to_csv(results: List[BusinessResult], filepath: str) -> None:
    fieldnames = [f.name for f in fields(BusinessResult)]
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(r.to_dict())
