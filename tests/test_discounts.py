import pytest

from assistant.agent import Request, Result
from assistant.model import Action
from assistant.tools import run_action


@pytest.mark.parametrize("value", [None, True, 0, -1, "nan", "inf", 101, "invalid", 10**400])
def test_invalid_percentage_never_applies(value):
    result = Result()
    action = Action("apply_discount", {"account": "demo", "percent": value})
    run_action(action, Request("", customer_id="demo"), lambda _: True, result)
    assert not result.discounts


@pytest.mark.parametrize("value, approved, expected", [(10, False, 1), (11, False, 0), (11, True, 1)])
def test_manager_approval(value, approved, expected):
    result = Result()
    action = Action("apply_discount", {"account": "demo", "percent": value})
    run_action(action, Request("", customer_id="demo"), lambda _: approved, result)
    assert len(result.discounts) == expected
