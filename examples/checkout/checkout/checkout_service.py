"""Works out what a customer pays. All amounts are whole pence."""


class CheckoutService:
    def total(self, goods, delivery, discount_percent=0):
        order = goods + delivery
        return order - order * discount_percent // 100
