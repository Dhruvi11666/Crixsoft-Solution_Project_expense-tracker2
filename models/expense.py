"""Expense SQLAlchemy model and shared field choices."""

from datetime import datetime, date

from extensions import db

CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Entertainment",
    "Healthcare",
    "Education",
    "Rent",
    "Other",
]

PAYMENT_METHODS = [
    "Cash",
    "Credit Card",
    "Debit Card",
    "UPI",
    "Bank Transfer",
]

SORT_OPTIONS = {
    "newest": ("date", "desc"),
    "oldest": ("date", "asc"),
    "highest": ("amount", "desc"),
    "lowest": ("amount", "asc"),
}


class Expense(db.Model):
    """A single personal expense record."""

    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    category = db.Column(db.String(40), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    payment_method = db.Column(db.String(40), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def amount_float(self):
        """Return amount as float for charts and JSON."""
        return float(self.amount)

    def to_dict(self):
        """Serialize the expense for templates or JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "amount": self.amount_float(),
            "category": self.category,
            "date": self.date.isoformat() if self.date else "",
            "payment_method": self.payment_method,
            "description": self.description or "",
            "created_at": self.created_at.isoformat() if self.created_at else "",
        }

    def __repr__(self):
        return f"<Expense {self.id} {self.title} {self.amount}>"
