# Discount is applied to delivery

**Goal:** the discount applies to goods, never to delivery.

**Included:** the checkout total, and refunds for a whole order.

**Not included:** refunds for part of an order, and other behaviour changes.

**Done when:**

- £100 of goods, 10% off and £5 delivery cost £95.
- Refunding that whole order returns £95.
- A test covers each case above, and all tests pass.

**Stop and ask if:**

- The pricing rules do not answer a question about discounts or refunds.

**Read first:** `docs/pricing-rules.md`
