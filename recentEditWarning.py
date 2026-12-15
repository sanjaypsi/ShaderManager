"""Best-effort, client-clock recent edit warnings for testing only.

Tracker history snapshots contain the state before each update. Compare each
snapshot with the following state to infer which fields changed.
"""
from datetime import datetime, timedelta, timezone
from typing import Any


def recentFieldChanges(
    currentData: dict[str, Any], histories: list[dict[str, Any]],
    now: datetime | None = None,
) -> dict[str, dict[str, Any]]:
    now = now or datetime.now(timezone.utc)
    newerData = currentData
    changes: dict[str, dict[str, Any]] = {}
    missing = object()
    for history in histories:
        snapshot = history.get('snapshot')
        if not isinstance(snapshot, dict) or not isinstance(snapshot.get('data'), dict):
            continue
        olderData = snapshot['data']
        timestamp = str(history.get('modified_at_utc') or '')
        try:
            when = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
        except ValueError:
            newerData = olderData
            continue
        if now - timedelta(minutes=5) <= when <= now:
            for key in newerData.keys() | olderData.keys():
                if key not in changes and newerData.get(key, missing) != olderData.get(key, missing):
                    changes[key] = {
                        'user': str(history.get('modified_by') or 'Unknown user'),
                        'studio': str(history.get('studio') or ''),
                        'time': when.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z'),
                        # The warning must show the freshly fetched current
                        # value, even if an older history entry identified
                        # the most recent recorded change for this field.
                        'value': currentData.get(key, ''),
                    }
        newerData = olderData
    return changes
