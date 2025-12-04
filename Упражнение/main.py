from jes import JES
from errors import ServiceError

# Список коммунальных услуг
SERVICES = ["Водоснабжение", "Электроснабжение", "Отопление", "Газоснабжение", "Вывоз мусора"]

def print_menu():
    print("\n=== МЕНЮ ЖЭС ===")
    print("1. Добавить или изменить тариф на услугу")
    print("2. Показать все услуги и тарифы")
    print("3. Показать среднюю стоимость услуг")
    print("4. Показать общую сумму всех тарифов")
    print("5. Изменить вс6е тарифы на %")
    print("0. Выход")

def read_int(prompt: str) -> int:
    while True:
        s = input(prompt).strip()
        try:
            return int(s)
        except ValueError:
            print("Ошибка: нужно ввести целое число.")

def read_int_in_range(prompt: str, min_v: int, max_v: int) -> int:
    while True:
        v = read_int(prompt)
        if min_v <= v <= max_v:
            return v
        print(f"Ошибка: число должно быть от {min_v} до {max_v}.")

def read_float_in_range(prompt: str, min_v: float, max_v: float) -> float:
    while True:
        s = input(prompt).strip().replace(",", ".")
        try:
            val = float(s)
            if min_v <= val <= max_v:
                return val
            print(f"Ошибка: число должно быть от {min_v:.2f} до {max_v:.2f}.")
        except ValueError:
            print("Ошибка: нужно ввести число (например 2.50).")

def read_service_by_number() -> str:
    print("Выберите услугу:")
    for i, name in enumerate(SERVICES, start=1):
        print(f"{i}. {name}")
    n = read_int_in_range("Номер: ", 1, len(SERVICES))
    return SERVICES[n - 1]

def add_or_update_service_flow(system: JES):
    service = read_service_by_number()
    price = read_float_in_range("Введите тариф (руб. за ед.): ", 0.01, 10000.00)
    print("Тип тарифа: 1) Стандартный   2) Льготный")
    t = read_int_in_range("> ", 1, 2)
    is_priv = (t == 2)
    disc = 0.0
    if is_priv:
        disc = read_float_in_range("Скидка, % (0..100): ", 0.0, 100.0)

    system.set_or_add_service(name=service, price=price, is_privileged=is_priv, discount_percent=disc)
    msg_disc = f", скидка {disc:.0f}%" if is_priv else ""
    print(f"Тариф сохранён: {service} = {price:.2f} руб{msg_disc}")

def list_services_flow(system: JES):
    items = system.list_services()
    print("Услуги и тарифы:")
    if not items:
        print("(пусто)")
        return
    for s in items:
        print(f" - {s.name}: {s.final_price()}")

def average_flow(system: JES):
    try:
        avg = system.average_price()
        print(f"Средняя стоимость услуг: {avg}")
    except ServiceError as e:
        print("Ошибка:", e)

def sum_all_services_flow(system: JES):
    try:
        total = system.total_final_price()
        print(f"Общая сумма всех тарифов: {total}")
    except ServiceError as e:
        print("Ошибка:", e)

def increase_all_tariffs_flow(system: JES):
    percent = read_float_in_range(
        "На сколько процентов изменить тарифы (можно -100..500, например -10 для снижения): ",
        -100.0, 500.0
    )
    try:
        system.increase_all_prices(percent)
        print(f"Готово: тарифы изменены на {percent:.2f}%")
    except (ValueError, ServiceError) as e:
        print("Ошибка:", e)

def main():
    system = JES()

    try:
        import services
        services.seed_defaults(system)
    except Exception:
        pass

    while True:
        print_menu()
        choice = read_int("Выберите пункт меню: ")
        try:
            if choice == 1:
                add_or_update_service_flow(system)
            elif choice == 2:
                list_services_flow(system)
            elif choice == 3:
                average_flow(system)
            elif choice == 4:
                sum_all_services_flow(system)
            elif choice == 5:
                increase_all_tariffs_flow(system)
            elif choice == 0:
                print("Выход...")
                break
            else:
                print("Нет такого пункта меню!")
        except (ValueError, ServiceError) as e:
            print("Ошибка:", e)

if __name__ == "__main__":
    main()
#MRO - Method Resolution Order