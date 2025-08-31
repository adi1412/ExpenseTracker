from __future__ import annotations
import csv
import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .models import Expense, Budget


class Storage:
    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)
        self.data_dir = self.base_dir / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.expenses_csv = self.data_dir / "expenses.csv"
        self.budget_json = self.data_dir / "budget.json"
        # Create expenses.csv if it does not exist
        if not self.expenses_csv.exists():
            with self.expenses_csv.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["date", "category", "amount", "description"])
                writer.writeheader()
        # Create budget.json if it does not exist
        if not self.budget_json.exists():
            self.budget_json.write_text(json.dumps({"month": "", "total": 0, "saved_at": datetime.utcnow().isoformat()}, indent=2), encoding="utf-8")

    # Expenses
    def load_expenses(self) -> List[Expense]:
        expenses: List[Expense] = []
        if not self.expenses_csv.exists():
            return expenses
        with self.expenses_csv.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    # Normalize keys
                    record = {
                        "date": row.get("date"),
                        "category": row.get("category"),
                        "amount": row.get("amount"),
                        "description": row.get("description", ""),
                    }
                    expenses.append(Expense.from_dict(record))
                except Exception:
                    # Skip invalid rows
                    continue
        return expenses

    def save_expenses(self, expenses: List[Expense]) -> None:
        with self.expenses_csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["date", "category", "amount", "description"])
            writer.writeheader()
            for e in expenses:
                writer.writerow({
                    "date": e.date.strftime("%Y-%m-%d"),
                    "category": e.category,
                    "amount": f"{e.amount:.2f}",
                    "description": e.description,
                })

    # Budget
    def load_budget(self) -> Optional[Budget]:
        if not self.budget_json.exists():
            return None
        try:
            data = json.loads(self.budget_json.read_text(encoding="utf-8"))
            month = data.get("month")
            total = float(data.get("total"))
            return Budget(month=month, total=total)
        except Exception:
            return None

    def save_budget(self, budget: Budget) -> None:
        payload = {"month": budget.month, "total": budget.total, "saved_at": datetime.utcnow().isoformat()}
        self.budget_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
