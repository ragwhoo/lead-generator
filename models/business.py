from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BusinessResult:
    name: str = ""
    phone: str = ""
    website: str = ""
    address: str = ""
    rating: Optional[float] = None
    review_count: Optional[int] = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "phone": self.phone,
            "website": self.website,
            "address": self.address,
            "rating": self.rating,
            "review_count": self.review_count,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "BusinessResult":
        return cls(
            name=d.get("name", ""),
            phone=d.get("phone", ""),
            website=d.get("website", ""),
            address=d.get("address", ""),
            rating=d.get("rating"),
            review_count=d.get("review_count"),
        )
