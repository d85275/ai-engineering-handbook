# Checkout

Works out what a customer pays, and what a customer gets back.

## First steps for a new colleague

1. Clone the project and run the tests: `python3 -m unittest discover`. If they do not pass, find out why before you use the agent.
2. Ask a colleague for the test keys, and put them in `.env`. Never use real keys.
3. Read `CLAUDE.md` and everything in `.claude/`. These files influence what the agent does on your computer.
4. Start Claude Code in the project folder. It asks whether you trust the folder. Say yes only after step 3.
5. Type `/context all`, and check that `CLAUDE.md` is listed under **Memory files**.
6. Do one small, real ticket, and ask a colleague to review it with you.
7. Write down everything that was confusing, and tell the owner of the setup.

## Changing the setup

`CLAUDE.md`, `.claude/` and this page belong to the whole team. Change them through a pull request.
