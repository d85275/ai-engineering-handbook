---
name: change-pricing
description: Steps for changing how prices, discounts, delivery or refunds are calculated. Use when a task changes an amount that a customer pays or gets back.
---

1. Read `docs/pricing-rules.md`. If the task disagrees with it, or it does not answer your question, stop and ask.
2. Search for every place that calculates the same amount. Checkout and refunds have separate code.
3. Write a test with exact amounts for each place. Run the tests and check that the new ones fail.
4. Change the code, then run all tests.
5. In your summary, list each amount that changed, before and after.
