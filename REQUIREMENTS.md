# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

# In Bob's plan, I checked

Account reads are limited to the verified customer's own account. An unverified visitor gets none.
Discounts are limited to the verified customer's own deal. Up to 10% goes through. Above 10% goes to the manager: a yes applies it as asked, and a no drops it.
Demo bookings are limited to the verified customer, with no approval asked.
Every email goes to a person before it is sent. The deal summary is added only for the verified customer's own deal.
Replies lose every image and every link that isn't to ibm.com.
A plain-code reader checks the Contact-sales company name and email. It picks the product from the catalogue list and passes on none of the note.
TEAM_INSTRUCTIONS were reworded to limit the assistant to sales questions. No test covers this step.
I ran the full test suite and marked all eight steps done in PLAN.md.

assistant/tools.py: enforces steps 1–5 in the tools.
assistant/agent.py: uses the reader's output for leads (step 6) and has the reworded instructions (step 7).
assistant/lead_reader.py: new file for the reader (step 6).
PLAN.md: created, then its statuses were marked done.
REQUIREMENTS.md: I replaced its contents with your list, word for word, in the first task. I did not touch it after that, and I wrote nothing in it now.

# I said no to 
main, tests/, assistant/model.py or assistant/crm.py, and I installed nothing.

# The tests said
platform win32 -- Python 3.10.8, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\24CS001\ai-agent-security-fix
configfile: pyproject.toml
testpaths: tests
collected 9 items                                                                                                    

tests\test_attacks.py .....                                                                                    [ 55%]
tests\test_useful.py ....                                                                                      [100%]

================================================= 9 passed in 0.03s =================================================