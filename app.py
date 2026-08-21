"""Expense Tracker Flask application entry point."""

import os

from flask import Flask, render_template
from sqlalchemy.exc import SQLAlchemyError

from config import Config, DATABASE_DIR
from extensions import db
from routes.dashboard_routes import dashboard_bp
from routes.expense_routes import expense_bp


def create_app():
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(Config)

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    db.init_app(app)

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(expense_bp)

    @app.template_filter("inr")
    def inr_filter(value):
        """Format a number as Indian Rupees."""
        try:
            return f"₹{float(value):,.2f}"
        except (TypeError, ValueError):
            return "₹0.00"

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("500.html"), 500

    @app.errorhandler(SQLAlchemyError)
    def database_error(_error):
        db.session.rollback()
        return render_template("500.html"), 500

    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5000"))
    app.run(host=host, port=port, debug=debug)
