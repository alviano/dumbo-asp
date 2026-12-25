"""The core templates do not ground more than recorded (see `sizes.py`, which measures how large an input they take).

After a change that makes a template ground differently on purpose: `python -m tests.templates.test_sizes`."""
import json

import pytest

from tests.templates import sizes

SIZE = 25
SMALLER = {"@dumbo/all simple directed paths": 10, "@dumbo/all simple directed paths and their length": 10}
RECORDED: dict[str, int] = json.loads(sizes.RECORD.read_text()) if sizes.RECORD.exists() else {}


def ground_rules(name: str) -> int | None:
    return sizes.ground_rules(name, SMALLER.get(name, SIZE), seconds=60)


def test_every_template_is_recorded():
    assert sorted(RECORDED) == sorted(sizes.names())


@pytest.mark.parametrize("name", sizes.names())
def test_ground_size(name):
    rules = ground_rules(name)
    assert rules is not None, "grounding over the limits"
    assert rules <= RECORDED[name] * 1.1 + 10


if __name__ == "__main__":
    sizes.RECORD.write_text(json.dumps({name: ground_rules(name) for name in sizes.names()},
                                       indent=1) + "\n")
