from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import List


@dataclass
class Expense:
    date: date
    category: str
    amount: float
    description: str = ""

    @staticmethod
    def from_dict(data: dict) -> "Expense":
        # Validate and parse date
        raw_date = data.get("date")
        if isinstance(raw_date, date):
            parsed_date = raw_date
        else:
            try:
                parsed_date = datetime.strptime(str(raw_date), "%Y-%m-%d").date()
            except Exception as ex:
                raise ValueError(f"Invalid date format: {raw_date}") from ex

        # Validate category
        category = str(data.get("category", "")).strip()
        if not category:
            raise ValueError("Category is required")

        # Validate amount
        try:
            amount = float(data.get("amount"))
        except Exception as ex:
            raise ValueError("Amount must be a number") from ex
        if amount < 0:
            raise ValueError("Amount must be non-negative")

        description = str(data.get("description", "")).strip()

        return Expense(date=parsed_date, category=category, amount=amount, description=description)


@dataclass
class Budget:
    month: str  # YYYY-MM
    total: float
    created_at: datetime = field(default_factory=datetime.utcnow)

    def remaining(self, expenses: List[Expense]) -> float:
        spent = sum(e.amount for e in expenses if e.date.strftime('%Y-%m') == self.month)
        return self.total - spent
