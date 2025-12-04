from money import Money
from strategy import RegularStrategy, PrivilegedStrategy

def seed_defaults(jes):
    jes.add_service("Водоснабжение", Money(45.50, "RUB"), RegularStrategy())
    jes.add_service("Электроснабжение", Money(5.20, "RUB"), RegularStrategy())
    jes.add_service("Льготное отопление", Money(1800.00, "RUB"), PrivilegedStrategy(30))