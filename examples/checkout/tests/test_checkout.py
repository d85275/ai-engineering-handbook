import unittest

from checkout.checkout_service import CheckoutService
from checkout.refund_service import RefundService


class CheckoutTest(unittest.TestCase):
    def test_order_without_discount(self):
        self.assertEqual(CheckoutService().total(goods=10000, delivery=500), 10500)

    def test_refund_without_discount(self):
        self.assertEqual(RefundService().refund_order(goods=10000, delivery=500), 10500)


if __name__ == "__main__":
    unittest.main()
