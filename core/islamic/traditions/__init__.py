"""Traditions package — comparative religious and philosophical principles.

Provides structured access to ethical and philosophical principles across
major world traditions for comparison with Islamic sources.

Usage:
    from core.islamic.traditions.traditions_registry import TraditionsRegistry

    registry = TraditionsRegistry()
    print(registry.list_traditions())
    principles = registry.get("jewish").get_principles("ethics")
"""
