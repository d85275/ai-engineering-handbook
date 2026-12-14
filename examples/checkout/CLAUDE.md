# Checkout project

## Check your work

- Run all tests: `python3 -m unittest discover`
- For a bug, write a test that fails before you change the code.
- When the change is committed, ask the `reviewer` agent to check it. If its third review still finds problems that matter, stop and report.
- When you finish, show the command you ran and its output. Say what you did not check.

## Rules for every task

- Work on a branch, never on `main`.
- Change only what the ticket asks for. Do not reformat other code.
- If the same test still fails after three attempts, stop and report what you tried.
- If a rule or a permission stops you, say which one. Do not look for another way around it.

## Where to look

- Discount, delivery and refund rules: `docs/pricing-rules.md`
- How to write a ticket: `docs/ticket-template.md`
