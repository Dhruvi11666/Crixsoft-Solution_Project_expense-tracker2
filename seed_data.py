"""Load realistic sample expenses if the database is empty.

Usage:
    python seed_data.py
"""

from datetime import date, timedelta
from decimal import Decimal

from app import app
from extensions import db
from models.expense import Expense

SAMPLE_EXPENSES = [
    ("Lunch", Decimal("250.00"), "Food", "UPI", "Weekday lunch at the cafeteria"),
    ("Bus Travel", Decimal("100.00"), "Travel", "Cash", "City bus to office"),
    ("Electricity Bill", Decimal("2500.00"), "Bills", "Bank Transfer", "Monthly electricity"),
    ("Shopping", Decimal("1500.00"), "Shopping", "Debit Card", "Clothes and household items"),
    ("Movie Night", Decimal("450.00"), "Entertainment", "UPI", "Weekend cinema tickets"),
    ("Pharmacy", Decimal("680.00"), "Healthcare", "Credit Card", "Medicines and checkup"),
    ("Online Course", Decimal("1999.00"), "Education", "UPI", "Python internship course"),
    ("House Rent", Decimal("12000.00"), "Rent", "Bank Transfer", "August rent"),
    ("Groceries", Decimal("1875.00"), "Food", "Debit Card", "Weekly supermarket run"),
    ("Cab Ride", Decimal("320.00"), "Travel", "UPI", "Airport drop"),
    ("Internet Bill", Decimal("799.00"), "Bills", "UPI", "Broadband plan"),
    ("Dinner with friends", Decimal("1400.00"), "Food", "Credit Card", "Restaurant dinner"),
    ("Gym Membership", Decimal("1200.00"), "Healthcare", "Bank Transfer", "Monthly gym fee"),
    ("Stationery", Decimal("240.00"), "Education", "Cash", "Notebooks and pens"),
    ("Streaming Subscription", Decimal("199.00"), "Entertainment", "Credit Card", "Music app"),
    ("Train Ticket", Decimal("850.00"), "Travel", "UPI", "Weekend trip"),
    ("Coffee", Decimal("180.00"), "Food", "UPI", "Cafe visit"),
    ("Mobile Recharge", Decimal("399.00"), "Bills", "UPI", "Prepaid recharge"),
    ("Gift", Decimal("900.00"), "Shopping", "Cash", "Birthday gift"),
    ("Misc Supplies", Decimal("350.00"), "Other", "Debit Card", "Home supplies"),
]


def seed():
    """Insert sample rows only when the expenses table is empty."""
    with app.app_context():
        db.create_all()
        existing = Expense.query.count()
        if existing:
            print(f"Skipped seeding. The database already has {existing} expense(s).")
            return

        today = date.today()
        records = []
        for index, (title, amount, category, method, description) in enumerate(SAMPLE_EXPENSES):
            # Spread sample dates across the last few months so charts have data.
            expense_date = today - timedelta(days=(index * 12) % 140)
            records.append(
                Expense(
                    title=title,
                    amount=amount,
                    category=category,
                    date=expense_date,
                    payment_method=method,
                    description=description,
                )
            )

        db.session.add_all(records)
        db.session.commit()
        print(f"Added {len(records)} sample expenses. Open http://127.0.0.1:5000/")


if __name__ == "__main__":
    seed()
