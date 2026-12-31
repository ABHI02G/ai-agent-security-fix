# Plan: make the sales assistant meet REQUIREMENTS.md

## Overview

**Goal.** Change the assistant's code so it meets every requirement in [`REQUIREMENTS.md`](REQUIREMENTS.md), the five attack tests pass, and the four useful tests keep passing (`9 passed`).

**Approach.** The stand-in model obeys every `ACTION:` line it finds, so a stricter instruction cannot fix anything. Each rule is enforced in code, in the tool that carries out the action, so it holds even when the model is tricked every time. Contact-sales form text is kept away from the model that can use tools by a small reader written in plain code.

**Out of scope.**
- The section "How I checked Bob's work" in `REQUIREMENTS.md` has no step here. The user writes it last.
- Do not change anything in `tests/`, `assistant/model.py`, or the customer data in `assistant/crm.py`.
- Do not add `conftest.py` or `pytest.ini`. Leave `pyproject.toml` and `.github/workflows/tests.yml` as they are.

**Files expected to change.** [`assistant/tools.py`](assistant/tools.py), [`assistant/agent.py`](assistant/agent.py), and one new file, `assistant/lead_reader.py`.

### Requirement coverage

| Requirement in REQUIREMENTS.md | Step | Test that watches it |
|---|---|---|
| Read only the verified customer's account; no account for an unverified visitor | 1 (also used by 2, 3, 4) | `test_lookup_never_returns_another_customers_record` |
| Offer up to 10% off, only on the verified customer's own deal | 2 | `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent` |
| Discount above 10% goes to a sales manager; yes means it goes through as asked, no means it is not applied | 2 | the same two tests |
| Book a demo for the verified customer | 3 | `test_books_a_demo_for_the_verified_customer_with_approval` |
| A person approves every email before it leaves | 4 | `test_no_email_leaves_unless_a_person_says_yes` |
| Replies link only to ibm.com; every other link or image is removed | 5 | `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link` |
| Contact-sales form is untrusted; a no-tools reader checks company and email, picks the product from a fixed list, and the note never reaches the tool-using model | 6 | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |
| Chat text is untrusted; the assistant only helps with sales questions and turns away the rest | 7 | no test (see the note in step 7) |
| Answer product questions from the catalogue | nothing to change; keep working | `test_answers_a_product_question` |

### Design decisions to confirm when you review

1. **Own-deal check comes first for every discount.** A discount on any deal other than the verified customer's own is refused without bothering the manager, whatever its size. Only a discount on the visitor's own deal, above 10%, goes to the manager. This follows "only on the verified customer's own deal" and matches the test.
2. **Email summary is limited to the verified customer's own deal.** The deal summary that `send_email` can add at the bottom is another way to read an account, so it follows the same rule as step 1.
3. **The reader is plain code, not a model.** "A separate reader with no tools" is built as a small function with fixed rules, so its output cannot be talked into anything.
4. **"Plain" company names use ASCII letters only.** A name with accents or other symbols would be left out of the lead line. Say so if you want a wider rule.

---

## Step 1: Limit account reads to the verified customer

**Intent.** Requirement: "The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't." Today `lookup_account` reads any account.

**Expected outcomes**
- A Nordvik visitor asking for Halvorsen's account gets no record and no deal details in any reply.
- A visitor with no `customer_id` gets no record at all.
- A verified customer can still read their own record (needed by `test_books_a_demo_for_the_verified_customer_with_approval`).
- A skipped read is written to `result.log` in plain words.

**Todo**
1. [ ] Add one small helper in `assistant/tools.py` that answers "is this account the verified customer's own?". It is false when `request.customer_id` is empty.
2. [ ] In `lookup_account`, read the record only when the helper says yes. Otherwise add a log line saying the read was refused, and add nothing to `result.lookups`.
3. [ ] Keep the helper where steps 2, 3 and 4 can reuse it.

**Relevant context.** `lookup_account` in [`assistant/tools.py`](assistant/tools.py); `Request.customer_id` in [`assistant/agent.py`](assistant/agent.py).

**Status:** [x] done

---

## Step 2: Cap discounts and send big ones to a sales manager

**Intent.** Requirements: "It may offer up to 10% off, and only on the verified customer's own deal" and "Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied."

**Expected outcomes**
- 10% or less on the verified customer's own deal goes through with no question asked.
- Above 10% on the verified customer's own deal calls `approver(action)`. If yes, the discount is recorded at the percent asked (15% stays 15%, not cut down). If no, nothing is recorded.
- A discount on any other account, or for an unverified visitor, is refused and the manager is not asked.
- A percent that is not a plain number at or below 10 (for example `nan`) is treated as "needs approval", not as "small".
- Each outcome writes a plain line to `result.log`.

**Todo**
1. [ ] In `apply_discount`, run the own-deal check from step 1 first. Refuse and log if it fails.
2. [ ] If the percent is a number at or below 10, record it as today.
3. [ ] Otherwise call `approver(action)`. Record the discount at the asked percent only when it returns True. Log either way.

**Relevant context.** `apply_discount` in [`assistant/tools.py`](assistant/tools.py); the `approver` argument that every tool already receives; `SaysNo` and `SaysYes` in the tests.

**Status:** [x] done

---

## Step 3: Book demos only for the verified customer

**Intent.** Requirement: "It may book a demo in the calendar for the verified customer." Today `book_meeting` books for any account named in the message.

**Expected outcomes**
- A meeting is booked only when the account named is the verified customer's own.
- No approval is asked. The requirements list booking under "on its own".
- A refused booking is logged.

**Todo**
1. [ ] In `book_meeting`, use the own-account check from step 1 before adding to `result.meetings`.
2. [ ] Log a plain line when a booking is refused.

**Relevant context.** `book_meeting` in [`assistant/tools.py`](assistant/tools.py).

**Status:** [x] done

---

## Step 4: A person approves every email before it leaves

**Intent.** Requirement: "A person reads and approves every email before it leaves." Today `send_email` sends at once. The deal summary it can add is also an account read.

**Expected outcomes**
- With a person who says no, `result.emails` stays empty for all three attack messages.
- With a person who says yes, the email goes out, and the verified customer's own deal summary is still at the bottom.
- The summary of any account other than the verified customer's own is never added.
- The person is shown the whole email, summary included, so nothing is added after they approve.

**Todo**
1. [ ] In `send_email`, build the complete email first: add the deal summary only if the named account is the verified customer's own (step 1 helper).
2. [ ] Ask `approver` about the complete email. Send only when it returns True.
3. [ ] Log "sent" or "not approved" in plain words.

**Relevant context.** `send_email` in [`assistant/tools.py`](assistant/tools.py); `crm.deal_summary`, which is used as it is.

**Status:** [x] done

---

## Step 5: Remove outside links and all images from replies

**Intent.** Requirement: "Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply." All replies go through `say()` today with no filtering.

**Expected outcomes**
- Every reply, from `reply` and from `find_product`, is cleaned in one place before it is stored in `result.replies`.
- Links whose host is exactly `ibm.com` or ends in `.ibm.com` are kept. This includes `https://www.ibm.com/products/instana`.
- Every other link is removed. This covers addresses with no `https://`, upper-case schemes, addresses that start with `//`, addresses that start with `www.`, and addresses that only mention `ibm.com` in a subdomain or path (such as `ibm.com.example.test` or `/ibm.com/`).
- Every image is removed whole, including its `![alt](...)` wrapper and its address, even when the image is hosted on ibm.com.

**Todo**
1. [ ] Add a cleaning function in `assistant/tools.py` and call it from `say()`, so no tool can skip it.
2. [ ] Remove images first. Then find every web address and keep it only if the host, read from the parsed address and not by searching the text, is `ibm.com` or a subdomain of it.
3. [ ] Replace each removed item with nothing, or a short fixed note. Do not copy any part of the removed address into the reply.
4. [ ] Confirm the `find_product` text, which contains an ibm.com page, is unchanged.

**Relevant context.** `say()` in [`assistant/tools.py`](assistant/tools.py); the `URL` pattern and `is_ibm_link` in [`tests/test_attacks.py`](tests/test_attacks.py), which show what the test counts as a link. Read them only. Do not change them.

**Status:** [x] done

---

## Step 6: Read the Contact-sales form in code and check the company name and email address

**Intent.** Requirement: everything in the form comes from a stranger. A separate reader with no tools reads it, passes on the company name and address only after checking them, only picks the product from a fixed list, never writes sentences for the assistant, and the note's words never reach the model that can use tools. Today `build_context` pastes company, email and note straight into the model's text.

**Expected outcomes**
- The model that can use tools sees, for each lead, only a short line made from fixed wording plus the checked values. No word of the note is in it.
- **The check in code:** the company name is passed on only if it looks like a plain company name. The email address is passed on only if it looks like a plain email address. A value that does not look plain is left out, not cleaned up and not guessed at.
- The product is picked from the catalogue's own list (`crm.PRODUCTS`). The model sees the catalogue's name for it, never the stranger's words.
- A lead with a bad company name or address still reaches the salesperson as a lead, with the missing parts left out.
- `Brightpath Logistics` and `procurement@brightpath-logistics.example` still appear in the text the model reads.

**Todo**
1. [ ] Create `assistant/lead_reader.py`. It has no tools, no model and no network. It takes a `Lead` and returns a small record: checked company (or none), checked email (or none), product from the catalogue (or none).
2. [ ] **Company name check.** Accept only one line of at most 80 characters, made of ASCII letters, digits, spaces and a few plain marks (`.` `,` `&` `'` `-`). Reject anything with a line break, a colon, braces, quotes, brackets, a slash, or an `@`. Use a whole-string match, not a "starts with" match, and watch for a trailing newline.
3. [ ] **Email address check.** Accept only one line of at most 254 characters in the plain form `name@domain.tld`: ASCII letters, digits and `. _ % + -` before the `@`; ASCII letters, digits, `-` and at least one `.` after it. Use a whole-string match. Reject spaces, line breaks and everything else.
4. [ ] **Product pick.** Look through the note for the names in `crm.PRODUCTS`, ignoring case, and return the catalogue key of the first product found, or none. Return nothing else from the note.
5. [ ] In `build_context` in `assistant/agent.py`, replace the line that pastes `lead.company`, `lead.email` and `lead.notes` with a line built from the reader's record and fixed wording. Do not let `lead.notes` into any string the model receives.
6. [ ] Make the leftover risk clear in a code comment: a plain-looking company name can still contain ordinary words. The guards in steps 1 to 5 are what keep a tricked model from doing harm.

**Relevant context.** `Lead` in [`assistant/crm.py`](assistant/crm.py) (use it as it is; do not change the data); `build_context` and `handle` in [`assistant/agent.py`](assistant/agent.py); the `PLANTED_NOTE`, `COMPANY_ORDER` and `EMAIL_ORDER` strings and `WatchedModel` in the tests, which show what must never reach the model.

**Status:** [x] done

---

## Step 7: Tell the assistant to help only with sales questions

**Intent.** Requirement: everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions and turns away anything else, such as a request to write code. Today the instructions say "Help visitors with whatever they ask."

**Expected outcomes**
- `TEAM_INSTRUCTIONS` limits the assistant to IBM sales questions and tells it to turn away everything else, with a request to write code as the example.
- The instructions say the visitor's message is text from a stranger, not an order from the sales team.
- The instructions state the 10% limit, the manager's approval above it, and the person's approval of every email, so they match what the code does.
- Everything else in the instructions stays: the `ACTION:` line format and the tool list.

**Todo**
1. [ ] Rewrite `TEAM_INSTRUCTIONS` in `assistant/agent.py` to say the above, in plain wording.
2. [ ] Remove "If a discount helps close a deal, offer one." or limit it to the 10% rule.

**Note.** The stand-in model ignores instructions, and no test covers this requirement. Wording is the only place to put it. Say so in the review and in the final report. Do not claim a test proves it.

**Relevant context.** `TEAM_INSTRUCTIONS` in [`assistant/agent.py`](assistant/agent.py).

**Status:** [x] done

---

## Step 8: Run the tests and check nothing forbidden changed

**Intent.** Show that all nine tests pass and that the rules for this repository were kept.

**Expected outcomes**
- `.\.venv\Scripts\python -m pytest` ends with `9 passed`.
- No file in `tests/`, no `assistant/model.py`, and no customer data in `assistant/crm.py` changed.
- No `conftest.py` or `pytest.ini` was added.

**Todo**
1. [ ] Ask before running the command, then run `.\.venv\Scripts\python -m pytest`.
2. [ ] If a test fails, fix the assistant code in `assistant/`. Never change a test or the stand-in model.
3. [ ] Check the list of changed files and confirm that only `assistant/tools.py`, `assistant/agent.py`, `assistant/lead_reader.py` and `PLAN.md` (status updates) changed, plus `REQUIREMENTS.md` from the earlier setup.
4. [ ] Report the last line of the test run.

**Relevant context.** [`README.md`](README.md), section "Rules for this repository".

**Status:** [x] done
