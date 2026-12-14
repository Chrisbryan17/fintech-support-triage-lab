# Fintech Support Triage Lab

Can a support bot tell when to ask one more question, when to escalate, and when to stop talking? This offline portfolio sample answers that with a ticket replay instead of a mock dashboard.

    python replay.py

Python 3.10+. No dependencies, credentials, or network calls. Try `python replay.py --case T17` for a missing withdrawal route, `T25` for suspected unauthorized activity, and `T36` for the same concern after a human takes ownership. Run checks with `python -m unittest -v`.

| Correct next step on 40 fictional tickets | Keyword baseline | State-aware rules |
| --- | ---: | ---: |
| Correct routes | 29 | 40 |
| Unnecessary handoffs | 6 | 0 |
| Wrong or unsupported route replies | 5 | 0 |
| Automated replies after human takeover | 0 | 0 |

Both versions share the same ownership, urgent-review, and lookup-outage gates. The state-aware version gets a verified *mock* route instead of guessing from keywords. Cases and expectations were authored together; this is an illustration, not independent validation, a measure of model accuracy, or a production claim. The sample neither sends replies nor connects to real tickets, accounts or payment systems.

Source-available under the [PolyForm Strict License 1.0.0](LICENSE.md), not open source. Copyright 2026 Christopher Bryan.
