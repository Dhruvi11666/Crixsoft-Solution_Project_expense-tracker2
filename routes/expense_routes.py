"""Expense CRUD, search/filter, delete, and CSV export routes."""

import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    Response,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError

from extensions import db
from models.expense import CATEGORIES, PAYMENT_METHODS, SORT_OPTIONS, Expense

expense_bp = Blueprint("expenses", __name__)


def _parse_amount(raw_value):
    """Parse and validate a money amount. Returns (Decimal, error_message)."""
    if raw_value is None or str(raw_value).strip() == "":
        return None, "Amount is required."
    try:
        amount = Decimal(str(raw_value).strip())
    except (InvalidOperation, ValueError):
        return None, "Amount must be a valid number."
    if amount <= 0:
        return None, "Amount must be greater than 0."
    return amount.quantize(Decimal("0.01")), None


def _parse_date(raw_value):
    """Parse a YYYY-MM-DD date. Returns (date, error_message)."""
    if not raw_value:
        return None, "Date is required."
    try:
        return datetime.strptime(raw_value, "%Y-%m-%d").date(), None
    except ValueError:
        return None, "Date is invalid. Use YYYY-MM-DD."


def _form_payload(form):
    """Collect form fields into a dict for re-displaying the form."""
    return {
        "title": form.get("title", "").strip(),
        "amount": form.get("amount", "").strip(),
        "category": form.get("category", ""),
        "date": form.get("date", ""),
        "payment_method": form.get("payment_method", ""),
        "description": form.get("description", "").strip(),
    }


def _validate_expense_form(form):
    """Validate add/edit form data. Returns (data_dict, errors_list)."""
    errors = []
    payload = _form_payload(form)

    if not payload["title"]:
        errors.append("Title cannot be empty.")

    amount, amount_error = _parse_amount(payload["amount"])
    if amount_error:
        errors.append(amount_error)

    expense_date, date_error = _parse_date(payload["date"])
    if date_error:
        errors.append(date_error)

    if not payload["category"]:
        errors.append("Category is required.")
    elif payload["category"] not in CATEGORIES:
        errors.append("Please choose a valid category.")

    if not payload["payment_method"]:
        errors.append("Payment method is required.")
    elif payload["payment_method"] not in PAYMENT_METHODS:
        errors.append("Please choose a valid payment method.")

    data = {
        "title": payload["title"],
        "amount": amount,
        "category": payload["category"],
        "date": expense_date,
        "payment_method": payload["payment_method"],
        "description": payload["description"] or None,
    }
    return data, errors, payload


def _filtered_query():
    """Build an expense query from search, category, date, and sort parameters."""
    query = Expense.query
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()
    sort = request.args.get("sort", "newest").strip() or "newest"

    if search:
        like = f"%{search}%"
        query = query.filter(
            or_(Expense.title.ilike(like), Expense.description.ilike(like))
        )

    if category and category in CATEGORIES:
        query = query.filter(Expense.category == category)

    parsed_start, start_error = (None, None)
    parsed_end, end_error = (None, None)
    if start_date:
        parsed_start, start_error = _parse_date(start_date)
        if parsed_start:
            query = query.filter(Expense.date >= parsed_start)
    if end_date:
        parsed_end, end_error = _parse_date(end_date)
        if parsed_end:
            query = query.filter(Expense.date <= parsed_end)

    if sort not in SORT_OPTIONS:
        sort = "newest"
    column_name, direction = SORT_OPTIONS[sort]
    column = getattr(Expense, column_name)
    query = query.order_by(column.desc() if direction == "desc" else column.asc(), Expense.id.desc())

    filters = {
        "q": search,
        "category": category,
        "start_date": start_date,
        "end_date": end_date,
        "sort": sort,
        "date_errors": [msg for msg in (start_error, end_error) if msg],
    }
    return query, filters


@expense_bp.route("/expenses")
def list_expenses():
    """Show all expenses with search, filter, and sort."""
    query, filters = _filtered_query()
    expenses = query.all()
    has_any = Expense.query.count() > 0
    return render_template(
        "expenses.html",
        expenses=expenses,
        categories=CATEGORIES,
        filters=filters,
        has_any=has_any,
    )


@expense_bp.route("/add-expense", methods=["GET", "POST"])
def add_expense():
    """Create a new expense."""
    if request.method == "POST":
        data, errors, payload = _validate_expense_form(request.form)
        if errors:
            for message in errors:
                flash(message, "danger")
            return render_template(
                "add_expense.html",
                categories=CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                form=payload,
            )
        try:
            expense = Expense(
                title=data["title"],
                amount=data["amount"],
                category=data["category"],
                date=data["date"],
                payment_method=data["payment_method"],
                description=data["description"],
            )
            db.session.add(expense)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            flash("Could not save the expense. Please try again.", "danger")
            return render_template(
                "add_expense.html",
                categories=CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                form=payload,
            )
        flash("Expense added successfully!", "success")
        return redirect(url_for("expenses.list_expenses"))

    return render_template(
        "add_expense.html",
        categories=CATEGORIES,
        payment_methods=PAYMENT_METHODS,
        form={},
    )


@expense_bp.route("/edit-expense/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    """Update an existing expense."""
    expense = db.session.get(Expense, expense_id)
    if expense is None:
        flash("That expense could not be found.", "warning")
        return redirect(url_for("expenses.list_expenses")), 302

    if request.method == "POST":
        data, errors, payload = _validate_expense_form(request.form)
        if errors:
            for message in errors:
                flash(message, "danger")
            return render_template(
                "edit_expense.html",
                expense=expense,
                categories=CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                form=payload,
            )
        try:
            expense.title = data["title"]
            expense.amount = data["amount"]
            expense.category = data["category"]
            expense.date = data["date"]
            expense.payment_method = data["payment_method"]
            expense.description = data["description"]
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            flash("Could not update the expense. Please try again.", "danger")
            return render_template(
                "edit_expense.html",
                expense=expense,
                categories=CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                form=payload,
            )
        flash("Expense updated successfully!", "success")
        return redirect(url_for("expenses.list_expenses"))

    form = {
        "title": expense.title,
        "amount": str(expense.amount),
        "category": expense.category,
        "date": expense.date.isoformat(),
        "payment_method": expense.payment_method,
        "description": expense.description or "",
    }
    return render_template(
        "edit_expense.html",
        expense=expense,
        categories=CATEGORIES,
        payment_methods=PAYMENT_METHODS,
        form=form,
    )


@expense_bp.route("/delete-expense/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    """Delete an expense after the user confirms in the UI."""
    expense = db.session.get(Expense, expense_id)
    if expense is None:
        flash("That expense could not be found.", "warning")
        return redirect(url_for("expenses.list_expenses"))
    try:
        db.session.delete(expense)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not delete the expense. Please try again.", "danger")
        return redirect(url_for("expenses.list_expenses"))
    flash("Expense deleted successfully.", "success")
    return redirect(url_for("expenses.list_expenses"))


@expense_bp.route("/export-csv")
def export_csv():
    """Download expenses as CSV, respecting current list filters when present."""
    query, _filters = _filtered_query()
    expenses = query.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["ID", "Title", "Amount", "Category", "Date", "Payment Method", "Description"]
    )
    for item in expenses:
        writer.writerow(
            [
                item.id,
                item.title,
                f"{item.amount_float():.2f}",
                item.category,
                item.date.isoformat(),
                item.payment_method,
                item.description or "",
            ]
        )

    csv_data = output.getvalue()
    filename = f"expenses_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    flash("CSV exported successfully!", "success")
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
