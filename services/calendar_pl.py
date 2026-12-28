"""Wspólna data dla treści, dziennika i wyzwań, również na serwerze UTC."""
from datetime import datetime
from zoneinfo import ZoneInfo


def get_today():
    return datetime.now(ZoneInfo("Europe/Warsaw")).date()
