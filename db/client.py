"""Supabase client singleton.

Instantiated once at module import time and reused across all DB calls.
Using a singleton avoids opening a new connection pool on every request,
which is especially important under concurrent FastAPI load.

In demo mode, a lightweight mock replaces the real client so the pipeline
runs without a Supabase connection.

Usage:
    from db.client import supabase
    result = supabase.table("vendor_ledger").select("*").eq("email", email).execute()
"""

from __future__ import annotations

from config import settings


class _DemoResponse:
    """Mock Supabase query response for demo mode."""

    def __init__(self):
        self.data = []
        self.count = 0


class _DemoQuery:
    """Mock Supabase query builder that accepts any chained call."""

    def __getattr__(self, name):
        def _passthrough(*args, **kwargs):
            return self
        return _passthrough

    def execute(self):
        return _DemoResponse()


class _DemoClient:
    """Mock Supabase client for demo mode — all writes are no-ops,
    all reads return empty results."""

    def table(self, name: str):
        return _DemoQuery()


if settings.demo_mode:
    supabase = _DemoClient()
else:
    from supabase import Client, create_client

    supabase: Client = create_client(
        supabase_url=settings.supabase_url,
        supabase_key=settings.supabase_key,
    )
