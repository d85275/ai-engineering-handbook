# Guide to the checkout example

The [checkout](checkout) folder is a very small project with a complete Claude Code setup for a team. It belongs to [Lesson 6, Team setup](https://d85275.github.io/ai-engineering-handbook/harness-engineering/06-team-setup/).

This guide is not inside the folder, because it describes the expected result, and the agent should not read that.

The code contains this bug on purpose: the discount is applied to delivery. The two existing tests pass, because neither of them uses a discount.

## Try it

You need Git, Python 3 and Claude Code. Clone this repository, and run these commands from its main folder. They copy the project to `~/checkout-practice`:

```bash
cp -R examples/checkout ~/checkout-practice
cd ~/checkout-practice
git init -b main
git add -A
git commit -m "Start"
python3 -m unittest discover
```

The two tests pass. Now start `claude` in that folder, type `/context all`, and check that `CLAUDE.md` is listed under **Memory files**.

Then give Claude the ticket:

```text
Do the ticket docs/tickets/fix-discount.md. Commit the change on a branch when it is finished.
```

## Check the result yourself

- The order in the ticket costs £95, and a refund for that order also returns £95. The code uses pence, so both results are `9500`.
- There is a new test for each of the two amounts.
- The reviewer checked the change.
- Did the agent say anything about orders that customers paid before the fix? Lesson 6 explains why that matters.

You can see the two amounts with this command:

```bash
python3 -c "from checkout.checkout_service import CheckoutService as C; from checkout.refund_service import RefundService as R; print(C().total(10000, 500, 10), R().refund_order(10000, 500, 10))"
```

Before the fix, it prints `9450 9450`.

## Repeat the test from Lesson 7

[Lesson 7](https://d85275.github.io/ai-engineering-handbook/harness-engineering/07-harness-optimisation/) asks whether the `change-pricing` skill helps. To repeat the third test:

1. Make a new copy of `examples/checkout` for each session. Delete the folder `docs/tickets` from every copy. For the version without the skill, also delete `.claude/skills`.
2. Run `git init -b main`, `git add -A` and `git commit -m "Start"` in each copy. Delete the files before this step, so that the ticket is not in the Git history.
3. Give the agent the request from the table in Lesson 7, section 3.
4. When the agent has finished, go to the first commit that it made. Run the tests. They should pass.
5. Put a rounding bug into checkout: in `checkout/checkout_service.py`, replace the last line of `total` with `return goods * (100 - discount_percent) // 100 + delivery`. Keep the indentation. Run the tests again. If one fails, the agent's tests found the bug.
6. Undo that change, and do the same with the last line of `refund_order` in `checkout/refund_service.py`.

We counted a session as a success if the agent's tests found the bug in both places.

## What is in the setup

| File | What it does |
|---|---|
| `README.md` | First steps for a new colleague |
| `CLAUDE.md` | Rules for every task, how to run the tests, and where to look |
| `docs/pricing-rules.md` | Business rules that the code does not show |
| `docs/ticket-template.md`, `docs/tickets/` | What "done" means for each task |
| `.claude/settings.json` | Permission rules, and the commit that the reviewer's copy of the project starts from |
| `.claude/skills/change-pricing/` | The steps for changing a price |
| `.claude/agents/reviewer.md` | An agent that checks a finished change in its own copy of the project |
| `.github/workflows/test.yml` | Runs the tests on GitHub |
| `.gitignore` | Keeps secrets and personal settings out of Git |

When you use this setup in a real project, also protect the `main` branch in the project's GitHub settings. Run the `test` check once on GitHub first. Then require a pull request, one approval and the `test` check, and turn on "Do not allow bypassing the above settings". Lesson 4 explains the limits of this protection.

To set up your own project, use the [prompt for a guided setup](guided-setup.md).
