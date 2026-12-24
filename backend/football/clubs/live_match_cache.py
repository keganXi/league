"""Process-local cache helpers for live match checkpoints.

Live match state is intentionally volatile: PostgreSQL receives the completed
fixture and its final accounting, not a serialized checkpoint every minute.
"""
from django.core.cache import cache


def live_match_cache_key(fixture_id):
    return f"live-match:{fixture_id}"


def get_live_match(fixture_id):
    return cache.get(live_match_cache_key(fixture_id))


def set_live_match(fixture_id, state):
    cache.set(live_match_cache_key(fixture_id), state, timeout=None)


def clear_live_match(fixture_id):
    cache.delete(live_match_cache_key(fixture_id))
