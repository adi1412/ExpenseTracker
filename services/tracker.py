from __future__ import annotations
from datetime import datetime
from typing import List, Optional, Tuple

from .models import Expense, Budget
from .storage import Storage


class ExpenseTrackerService:
    def __init__(self, storage: Storage):
        self.storage = storage
        self._expenses: List[Expense] = self.storage.load_expenses()
        self._budget: Optional[Budget] = self.storage.load_budget()

    # Expenses
    def add_expense(self, date_str: str, category: str, amount: float, description: str = "") -> Expense:
        expense = Expense.from_dict({
            "date": date_str,
            "category": category,
            "amount": amount,
            "description": description,
        })
        self._expenses.append(expense)
        return expense

    def get_expenses(self) -> List[Expense]:
        return list(self._expenses)

    def get_total(self) -> float:
        return sum(e.amount for e in self._expenses)

    # Budget
    def set_budget(self, month: str, total: float) -> Budget:
        # Validate month format YYYY-MM
        try:
            datetime.strptime(month + "-01", "%Y-%m-%d")
        except Exception as ex:
            raise ValueError("Month must be in YYYY-MM format") from ex
        if total < 0:
            raise ValueError("Budget must be non-negative")
        self._budget = Budget(month=month, total=total)
        return self._budget

    def budget_status(self) -> Tuple[Optional[Budget], Optional[float], Optional[float]]:
        if not self._budget:
            return None, None, None
        remaining = self._budget.remaining(self._expenses)
        spent = self._budget.total - remaining
        return self._budget, spent, remaining

    # Persistence
    def save(self) -> None:
        self.storage.save_expenses(self._expenses)
        if self._budget:
            self.storage.save_budget(self._budget)

    def reload(self) -> None:
        self._expenses = self.storage.load_expenses()
        self._budget = self.storage.load_budget()
