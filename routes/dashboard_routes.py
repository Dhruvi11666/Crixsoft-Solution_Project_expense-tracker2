"""Dashboard and reports routes."""

from flask import Blueprint, render_template

from models.expense import Expense
from utils.insights import (
    category_totals,
    generate_insights,
    get_dashboard_summary,
    monthly_totals,
    recent_expenses,
)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    """Home dashboard with totals, charts, insights, and recent activity."""
    summary = get_dashboard_summary()
    cat_labels, cat_values = category_totals()
    month_labels, month_values, year = monthly_totals()
    return render_template(
        "dashboard.html",
        summary=summary,
        insights=generate_insights(),
        recent=recent_expenses(),
        category_labels=cat_labels,
        category_values=cat_values,
        month_labels=month_labels,
        month_values=month_values,
        chart_year=year,
        has_data=summary["count"] > 0,
    )


@dashboard_bp.route("/reports")
def reports():
    """Reports page with totals, charts, and CSV export."""
    summary = get_dashboard_summary()
    cat_labels, cat_values = category_totals()
    month_labels, month_values, year = monthly_totals()
    category_rows = list(zip(cat_labels, cat_values))
    return render_template(
        "reports.html",
        summary=summary,
        insights=generate_insights(),
        category_rows=category_rows,
        category_labels=cat_labels,
        category_values=cat_values,
        month_labels=month_labels,
        month_values=month_values,
        chart_year=year,
        has_data=summary["count"] > 0,
        expense_count=Expense.query.count(),
    )
