# Black Box Recorder

A flight recorder for an AI sales assistant. It writes down every action the AI asked for, what the safety rules did about it, and whether a person was asked. If anyone edits an entry afterwards, the check catches it.

## Who it is for

- **Security and compliance teams** at companies that let an AI assistant talk to customers, read accounts, give discounts or send email.
- **Sales leaders** who are asked "what did the assistant promise that customer?" and need an answer they can prove.
- **Auditors and regulators** who want evidence of what an AI did, not a promise that it behaved.

## What it is worth to them

- **An answer after an incident.** When a customer says "your assistant offered me 40% off", the record shows the request, that the 10% limit stopped it, and that the manager said no.
- **Proof the guards work.** Each blocked attack is an entry, so the safety rules become evidence instead of a claim.
- **Tamper detection.** Each entry carries a fingerprint of itself and of the entry before it. Edit any entry and the check names the first one that no longer matches.
- **No leaked secrets in the log.** Email bodies, which can carry deal details, are stored only as fingerprints.
- **Nothing to install.** It uses only what Python already ships with.

## How it works

1. `handle()` in `assistant/agent.py` hands every action to the recorder (`assistant/recorder.py`), together with what the guards logged and whether `approver` was asked.
2. Each entry is hashed together with the previous entry's hash, which forms a chain.
3. `python -m assistant.blackbox verify` walks the chain and reports the first broken entry.
4. `python -m assistant.blackbox report` writes a one-page HTML report: green if intact, red if altered, with each action colored blocked, approved or allowed.

## What it does not do yet

- A chain detects edits and deletions in the middle. Cutting entries off the end, or rebuilding the whole chain, is not detected until the latest fingerprint is stored somewhere the attacker cannot reach, or signed.
- The demo plays invented scenarios against the stand-in model. It has not been used with a real AI model or real customers.
- The report shows what the guards logged. A reply that had an outside link removed is recorded as `done`, not as a removal.
