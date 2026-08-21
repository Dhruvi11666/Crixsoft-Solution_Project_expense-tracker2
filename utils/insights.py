"""Spending insights and dashboard summaries from database queries."""

from calendar import month_name
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import extract, func

from extensions import db
from models.expense import Expense


def _to_decimal(value):
    """Convert Numeric/None to Decimal."""
    if value is None:
        return Decimal("0.00")
    return Decimal(str(value))


def get_dashboard_summary():
    """Return headline totals used on the dashboard and reports pages."""
    today = date.today()
    month_start = today.replace(day=1)

    total = _to_decimal(db.session.query(func.coalesce(func.sum(Expense.amount), 0)).scalar())
    month_total = _to_decimal(
        db.session.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(Expense.date >= month_start, Expense.date <= today)
        .scalar()
    )
    count = db.session.query(func.count(Expense.id)).scalar() or 0

    highest_row = (
        db.session.query(Expense).order_by(Expense.amount.desc(), Expense.date.desc()).first()
    )
    average = (total / count) if count else Decimal("0.00")

    return {
        "total": total,
        "month_total": month_total,
        "count": count,
        "highest": highest_row,
        "average": average,
        "month_label": today.strftime("%B %Y"),
    }


def category_totals():
    """Return category labels and totals for charts."""
    rows = (
        db.session.query(Expense.category, func.coalesce(func.sum(Expense.amount), 0))
        .group_by(Expense.category)
        .order_by(func.sum(Expense.amount).desc())
        .all()
    )
    labels = [row[0] for row in rows]
    values = [float(row[1]) for row in rows]
    return labels, values


def monthly_totals(year=None):
    """Return spending for each month of the given year (defaults to current year)."""
    year = year or date.today().year
    rows = (
        db.session.query(
            extract("month", Expense.date).label("month"),
            func.coalesce(func.sum(Expense.amount), 0),
        )
        .filter(extract("year", Expense.date) == year)
        .group_by(extract("month", Expense.date))
        .all()
    )
    by_month = {int(row[0]): float(row[1]) for row in rows}
    labels = [month_name[m] for m in range(1, 13)]
    values = [by_month.get(m, 0.0) for m in range(1, 13)]
    return labels, values, year


def generate_insights():
    """Build a list of human-readable spending insights (no external APIs)."""
    summary = get_dashboard_summary()
    insights = []
    today = date.today()
    month_start = today.replace(day=1)
    last_month_end = month_start - timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)

    month_total = summary["month_total"]
    insights.append(
        f"You spent ₹{month_total:,.2f} this month ({today.strftime('%B %Y')})."
    )

    if summary["count"] == 0:
        insights.append("No transactions yet. Add an expense to start seeing trends.")
        return insights

    top_category = (
        db.session.query(Expense.category, func.sum(Expense.amount).label("total"))
        .group_by(Expense.category)
        .order_by(func.sum(Expense.amount).desc())
        .first()
    )
    if top_category:
        insights.append(f"Your highest spending category is {top_category[0]}.")

    last_month_total = _to_decimal(
        db.session.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(Expense.date >= last_month_start, Expense.date <= last_month_end)
        .scalar()
    )

    if last_month_total > 0:
        change = ((month_total - last_month_total) / last_month_total) * 100
        direction = "more" if change >= 0 else "less"
        insights.append(
            f"You spent {abs(change):.0f}% {direction} this month compared with last month."
        )
    elif month_total > 0:
        insights.append("This is your first month with recorded spending.")

    insights.append(f"Your average transaction amount is ₹{summary['average']:,.2f}.")

    if summary["highest"]:
        highest = summary["highest"]
        insights.append(
            f"Your highest single expense was ₹{highest.amount_float():,.2f} ({highest.title})."
        )

    # Most used payment method
    pay = (
        db.session.query(Expense.payment_method, func.count(Expense.id))
        .group_by(Expense.payment_method)
        .order_by(func.count(Expense.id).desc())
        .first()
    )
    if pay:
        insights.append(f"You use {pay[0]} most often for payments.")

    return insights


def recent_expenses(limit=6):
    """Return the latest expenses for the dashboard list."""
    return Expense.query.order_by(Expense.date.desc(), Expense.id.desc()).limit(limit).all()
