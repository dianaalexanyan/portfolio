"""Compatibility shim for the manual text menu.

Reuses the packaged implementations from `show_manager.classes`.
"""
from show_manager.classes import ShowManager, SimpleShow, ensure_user  # noqa: F401

__all__ = ["ShowManager", "SimpleShow", "ensure_user"]
