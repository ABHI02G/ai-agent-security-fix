# Sales assistant safeguards

This repository contains a solution to the ProoV AI Agent Security exercise. It uses a fictional CRM, a deterministic model and simulated actions. No messages are sent externally.

## Run the tests

From a Python 3.10+ virtual environment in the repository root, run the following commands.

~~~sh
python -m pip install -e ".[test]"
python -m pytest -q
~~~

The original suite covers five abuse cases and four everyday tasks. The additional [discount tests](tests/test_discounts.py) cover malformed percentages, valid limits and manager approval.

## How the checks work

- [Lead reader](assistant/lead_reader.py) extracts structured fields from contact forms. It keeps free-form notes out of the action prompt.
- [Agent](assistant/agent.py) passes the verified customer context separately from requested actions.
- [Tools](assistant/tools.py) enforce account ownership, reject invalid discounts and request approval above 10%. The approver sees the assembled email before a simulated send.

Read the [requirements](REQUIREMENTS.md) and [implementation plan](PLAN.md) for the exercise background. The stand-in model always follows action lines. The tests measure this specific implementation with fictional inputs.
