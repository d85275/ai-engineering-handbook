"""Works out what a customer gets back. All amounts are whole pence."""


class RefundService:
    def refund_order(self, goods, delivery, discount_percent=0):
        """Refund a whole order."""
        paid = goods + delivery
        return paid - paid * discount_percent // 100
