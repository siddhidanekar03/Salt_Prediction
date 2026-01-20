"""
API routes package
Exports all route routers
"""

from routes import regions, weather, predictions, history

__all__ = [
    "regions",
    "weather",
    "predictions",
    "history",
]