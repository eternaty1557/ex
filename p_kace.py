import json
import logging
import os
from datetime import datetime

ORDERS_FILE = "orders.json"
LOG_FILE = "orders.log"

def setup_logging(logfile):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        filename=logfile
    )

def load_orders():
    try:
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logging.warning("Файл заказов не найден, создаётся новый.")
        return []
    except json.JSONDecodeError:
        logging.error("Ошибка формата JSON-файла.")
        return []

def save_orders(orders):
    try:
        with open(ORDERS_FILE, "w", encoding="utf-8") as f:
            json.dump(orders, f, ensure_ascii=False, indent=4)
        logging.info("Заказы сохранены в файл.")
    except Exception as e:
        logging.error(f"Ошибка при сохранении заказов: {e}")

def add_order(orders):
    try:
        client = input("Имя клиента: ").strip()
        if not client:
            raise ValueError("Имя клиента не может быть пустым.")
        product = input("Товар: ").strip()
        if not product:
            raise ValueError("Название товара не может быть пустым.")
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        order = {
            "id": len(orders) + 1,
            "client": client,
            "product": product,
            "date": date,
            "completed": False
        }
        orders.append(order)
        save_orders(orders)
        logging.info(f"Добавлен заказ: клиент={client}, товар={product}")
        print(f"Заказ №{order['id']} добавлен.")
    except ValueError as e:
        logging.warning(f"Некорректный ввод: {e}")
        print(f"Ошибка: {e}")

def view_orders(orders):
    if not orders:
        print("Заказов нет.")
        return
    print(f"\n{'№':<5} {'Клиент':<20} {'Товар':<20} {'Дата':<20} {'Статус'}")
    print("-" * 75)
    for o in orders:
        status = "✓ Выполнен" if o["completed"] else "В работе"
        print(f"{o['id']:<5} {o['client']:<20} {o['product']:<20} {o['date']:<20} {status}")
    print()

def complete_order(orders):
    try:
        view_orders(orders)
        order_id = int(input("Введите номер выполненного заказа: "))
        for o in orders:
            if o["id"] == order_id:
                o["completed"] = True
                save_orders(orders)
                logging.info(f"Заказ №{order_id} отмечен как выполненный.")
                print(f"Заказ №{order_id} отмечен как выполненный.")
                return
        print("Заказ с таким номером не найден.")
        logging.warning(f"Заказ №{order_id} не найден.")
    except ValueError:
        logging.error("Некорректный ввод номера заказа.")
        print("Ошибка: введите корректный номер заказа.")

def delete_completed(orders):
    before = len(orders)
    orders[:] = [o for o in orders if not o["completed"]]
    after = len(orders)
    deleted = before - after
    save_orders(orders)
    logging.info(f"Удалено завершённых заказов: {deleted}")
    print(f"Удалено завершённых заказов: {deleted}")

def main():
    setup_logging(LOG_FILE)
    logging.info("Программа запущена.")
    orders = load_orders()

    while True:
        print("\nУчёт заказов")
        print("1. Добавить заказ")
        print("2. Просмотреть заказы")
        print("3. Отметить заказ выполненным")
        print("4. Удалить завершённые заказы")
        print("5. Выйти")

        try:
            choice = input("Выберите действие: ").strip()
            if choice == "1":
                add_order(orders)
            elif choice == "2":
                view_orders(orders)
            elif choice == "3":
                complete_order(orders)
            elif choice == "4":
                delete_completed(orders)
            elif choice == "5":
                logging.info("Программа завершена.")
                print("До свидания!")
                break
            else:
                print("Неверный выбор, попробуйте снова.")
        except Exception as e:
            logging.error(f"Неожиданная ошибка: {e}")
            print(f"Произошла ошибка: {e}")

if __name__ == "__main__":
    main()