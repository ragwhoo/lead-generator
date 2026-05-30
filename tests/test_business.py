import pytest
from models import BusinessResult


class TestBusinessResult:
    def test_to_dict_roundtrip(self):
        b = BusinessResult(
            name="Joe's Pizza",
            phone="555-0100",
            website="https://joespizza.com",
            address="123 Main St",
            rating=4.5,
            review_count=100,
        )
        d = b.to_dict()
        restored = BusinessResult.from_dict(d)
        assert restored == b

    def test_to_dict_with_none_values(self):
        b = BusinessResult(name="Test Biz")
        d = b.to_dict()
        assert d["rating"] is None
        assert d["review_count"] is None
