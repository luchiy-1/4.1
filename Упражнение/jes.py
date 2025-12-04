from money import Money
from errors import ServiceError
from strategy import BaseDiscountStrategy, RegularStrategy, PrivilegedStrategy

class BaseComponent:
    def __init__(self):
        self.ready = True

class LoggerMixin(BaseComponent):
    def __init__(self):
        super().__init__()
        self._logs = []

    def log(self, msg: str):
        self._logs.append(msg)

class ValidatorMixin(BaseComponent):
    def __init__(self):
        super().__init__()

    def _ensure_money(self, m):
        if not isinstance(m, Money):
            raise ServiceError("Сумма должна быть типом Money")

class Service:
    def __init__(self, name: str, base_price: Money, strategy: BaseDiscountStrategy):
        self.name = name.strip()
        self.base_price = base_price
        self.strategy = strategy

    def final_price(self):
        return self.strategy.apply(self.base_price)

    def __repr__(self):
        return f"Service('{self.name}', {self.final_price()})"

class JES(LoggerMixin, ValidatorMixin):
    def __init__(self):
        super().__init__()
        self._services = []

    def add_service(self, name: str, price: Money, strategy=None):
        self._ensure_money(price)
        if not name or not name.strip():
            raise ServiceError("Пустое название услуги")
        strategy = strategy or RegularStrategy()
        s = Service(name.strip(), price, strategy)
        self._services.append(s)
        self.log(f"Добавлена услуга: {s}")

    def set_or_add_service(self, name: str, price: float, is_privileged: bool,
                          discount_percent: float | None = None, currency: str = "RUB"):
        new_price = Money(price, currency)
        strategy = PrivilegedStrategy(discount_percent or 0.0) if is_privileged else RegularStrategy()

        found = None
        for s in self._services:
            if s.name.lower() == name.strip().lower():
                found = s
                break

        if found is not None:
            found.base_price = new_price
            found.strategy = strategy
            self.log(f"Обновлена услуга: {found}")
        else:
            self.add_service(name=name, price=new_price, strategy=strategy)

    def list_services(self):
        return list(self._services)

    def average_price(self) -> Money:
        if not self._services:
            raise ServiceError("Нет услуг")
        first = self._services[0].final_price()
        currency = first.currency
        total = Money(0, currency)
        for s in self._services:
            fp = s.final_price()
            if fp.currency != currency:
                raise ServiceError("Разные валюты услуг")
            total = total + fp
        return Money(total.amount / len(self._services), currency)

    def total_final_price(self):
        if not self._services:
            raise ServiceError("Нет услуг")
        first = self._services[0].final_price()
        currency = first.currency
        total = Money(0, currency)
        for s in self._services:
            fp = s.final_price()
            if fp.currency != currency:
                raise ServiceError("Разные валюты услуг")
            total = total + fp
        return total

    def increase_all_prices(self, percent: float):
        factor = 1 + float(percent) / 100.0
        if factor < 0:
            raise ValueError("Итоговый коэффициент не может быть отрицательным")
        for s in self._services:
            s.base_price = s.base_price * factor
        self.log(f"Массовое изменение цен: {percent:.2f}%")