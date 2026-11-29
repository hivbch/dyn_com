
import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "src")
)

from community_tracking import detect_dynamic_events


@pytest.mark.parametrize(
    "old_communities,new_communities,expected",
    [
        ([{1, 2, 3}], [{1, 2, 3}], "CONTINUED"),
        ([], [{3, 4}], "NEW"),
        ([{1, 2}], [], "DISAPPEARED"),
        ([{1, 2, 3, 4}], [{1, 2}, {3, 4}], "SPLIT"),
        ([{1, 2}, {3, 4}], [{1, 2, 3, 4}], "MERGE"),
    ],
    ids=[
        "continued",
        "new",
        "disappeared",
        "split",
        "merge"
    ]
)
def test_dynamic_events(old_communities, new_communities, expected):
    """Перевірка п'яти типів динамічних подій."""

    similarities, events = detect_dynamic_events(
        old_communities,
        new_communities,
        threshold=0.3
    )

    detected = {event["event"] for event in events}

    assert expected in detected
