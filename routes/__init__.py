"""Route blueprints."""

from routes.dashboard_routes import dashboard_bp
from routes.expense_routes import expense_bp

__all__ = ["dashboard_bp", "expense_bp"]
