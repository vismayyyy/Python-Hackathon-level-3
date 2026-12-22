from storage import *

DATA_FILE = "restaurant.json"
SLOTS = ["12:00", "13:00", "14:00", "18:00", "19:00", "20:00", "21:00"]
ORDER_STAGES = ["Placed", "Preparing", "Served", "Completed"]


def new_data():
    tables = []
    for number in range(1, 7):
        tables.append({"number": number, "capacity": 2 if number <= 3 else 4})
    return {"customers": [], "tables": tables, "reservations": [], "orders": [],
            "menu": [{"id": 1, "name": "Veg Sandwich", "category": "Snacks", "price": 100},
                     {"id": 2, "name": "Pasta", "category": "Main", "price": 200},
                     {"id": 3, "name": "Juice", "category": "Drinks", "price": 80}],
            "tax_rate": 0.05, "service_rate": 0.05}


def find_record(records, field, value):
    for record in records:
        if str(record[field]).lower() == str(value).lower():
            return record
    return None


def next_number(records, field):
    highest = 0
    for record in records:
        if record[field] > highest:
            highest = record[field]
    return highest + 1


def customer_details():
    return {"name": ask_text("Customer name: "), "phone": ask_text("Contact number: ")}


def customer_menu(data):
    action = choose(["Add", "Update", "Search", "Delete"])
    customers = data["customers"]
    if action == "Add":
        customer = customer_details()
        highest = 0
        for record in customers:
            if record["id"] > highest:
                highest = record["id"]
        for reservation in data["reservations"]:
            if reservation["customer_id"] > highest:
                highest = reservation["customer_id"]
        customer["id"] = highest + 1
        customers.append(customer)
        print("Customer ID:", customer["id"])
    else:
        query = ask_text("Customer ID or phone: ")
        customer = find_record(customers, "id", query)
        if customer is None:
            customer = find_record(customers, "phone", query)
        if customer is None:
            print("Customer not found.")
            return
        if action == "Search":
            print(customer)
        elif action == "Update":
            details = customer_details()
            for field in details:
                customer[field] = details[field]
            print("Customer updated.")
        elif input("Delete customer? (yes/no): ").strip().lower() == "yes":
            for reservation in data["reservations"]:
                if reservation["customer_id"] == customer["id"] and reservation["status"] == "Reserved":
                    print("Complete or cancel active reservations first.")
                    return
            customers.remove(customer)
            print("Customer deleted. Historical reservations remain.")


def table_status(data, date, slot):
    occupied = set()
    for reservation in data["reservations"]:
        if reservation["date"] == date and reservation["slot"] == slot and reservation["status"] == "Reserved":
            occupied.add(reservation["table"])
    return occupied


def show_tables(data, date, slot):
    occupied = table_status(data, date, slot)
    available = []
    for table in data["tables"]:
        status = "Occupied" if table["number"] in occupied else "Available"
        print("Table:", table["number"], "Seats:", table["capacity"], status)
        if status == "Available":
            available.append(table)
    return available


def manage_tables(data):
    action = choose(["View", "Add", "Update capacity"])
    if action == "View":
        show_records(data["tables"])
    elif action == "Add":
        number = ask_integer("Table number: ")
        if find_record(data["tables"], "number", number):
            print("Table already exists.")
            return
        data["tables"].append({"number": number, "capacity": ask_integer("Seats: ")})
        print("Table added.")
    else:
        table = find_record(data["tables"], "number", ask_integer("Table number: "))
        if table is None:
            print("Table not found.")
            return
        capacity = ask_integer("New capacity: ")
        for reservation in data["reservations"]:
            if reservation["table"] == table["number"] and reservation["status"] == "Reserved":
                if reservation["guests"] > capacity:
                    print("Capacity is below the guest count of an active reservation.")
                    return
        table["capacity"] = capacity
        print("Table updated.")


def reserve_table(data):
    customer_id = ask_integer("Customer ID: ")
    customer = find_record(data["customers"], "id", customer_id)
    if customer is None:
        print("Add the customer first.")
        return
    date = ask_date("Reservation date: ")
    slot = choose(SLOTS, "Time slot: ")
    seats = ask_integer("Guests: ")
    available = show_tables(data, date, slot)
    table_number = ask_integer("Table number: ")
    table = find_record(available, "number", table_number)
    if table is None or table["capacity"] < seats:
        print("Table unavailable or too small.")
        return
    reservation = {"id": next_number(data["reservations"], "id"), "customer_id": customer_id,
                   "name": customer["name"], "phone": customer["phone"], "date": date,
                   "slot": slot, "table": table_number, "guests": seats, "status": "Reserved"}
    data["reservations"].append(reservation)
    print("Reservation ID:", reservation["id"])


def search_reservations(data):
    field = choose(["Reservation ID", "Phone"])
    query = ask_text("Search value: ")
    key = "id" if field == "Reservation ID" else "phone"
    show_records(list(filter(lambda r: str(r[key]) == query, data["reservations"])))


def reservation_action(data):
    reservation = find_record(data["reservations"], "id", ask_integer("Reservation ID: "))
    if reservation is None or reservation["status"] != "Reserved":
        print("Active reservation not found.")
        return
    action = choose(["Cancel", "Complete"])
    for order in data["orders"]:
        if order["reservation_id"] == reservation["id"] and order["status"] != "Completed":
            print("Complete the order before closing this reservation.")
            return
    reservation["status"] = "Cancelled" if action == "Cancel" else "Completed"
    print("Reservation", reservation["status"])


def manage_menu(data):
    action = choose(["View", "Add", "Update"])
    if action == "View":
        show_records(data["menu"])
    elif action == "Add":
        item = {"id": next_number(data["menu"], "id"), "name": ask_text("Food name: "),
                "category": ask_text("Category: "), "price": ask_number("Price: ", 0.01)}
        data["menu"].append(item)
        print("Food ID:", item["id"])
    else:
        item = find_record(data["menu"], "id", ask_integer("Food ID: "))
        if item is None:
            print("Food not found.")
            return
        item["name"] = ask_text("Food name: ")
        item["category"] = ask_text("Category: ")
        item["price"] = ask_number("Price: ", 0.01)
        print("Menu updated.")


def print_bill(order):
    print("\nRESTAURANT BILL")
    print("Order:", order["id"], "Reservation:", order["reservation_id"])
    for line in order["items"]:
        print(line["name"], line["quantity"], "x", line["price"], "=", line["amount"])
    print("Subtotal:", order["subtotal"], "Discount:", order["discount"])
    print("Tax:", order["tax"], "Service charge:", order["service"])
    print("Total:", order["total"], "Status:", order["status"])


def place_order(data):
    reservation = find_record(data["reservations"], "id", ask_integer("Reservation ID: "))
    if reservation is None or reservation["status"] != "Reserved":
        print("Active reservation not found.")
        return
    for order in data["orders"]:
        if order["reservation_id"] == reservation["id"]:
            print("Order already exists for this reservation.")
            return
    show_records(data["menu"])
    lines = []
    subtotal = 0
    while True:
        item = find_record(data["menu"], "id", ask_integer("Food ID: "))
        if item is None:
            print("Food not found.")
            continue
        quantity = ask_integer("Quantity: ")
        amount = round(item["price"] * quantity, 2)
        lines.append({"id": item["id"], "name": item["name"], "quantity": quantity,
                      "price": item["price"], "amount": amount})
        subtotal += amount
        if input("Add another item? (yes/no): ").strip().lower() != "yes":
            break
    offer = choose(["No offer", "10% offer", "20% offer"])
    rate = 0
    if offer == "10% offer":
        rate = 0.10
    elif offer == "20% offer":
        rate = 0.20
    discount = round(subtotal * rate, 2)
    taxable = subtotal - discount
    tax = round(taxable * data["tax_rate"], 2)
    service = round(taxable * data["service_rate"], 2)
    order = {"id": next_number(data["orders"], "id"), "reservation_id": reservation["id"],
             "date": reservation["date"], "items": lines, "subtotal": round(subtotal, 2),
             "discount": discount, "tax": tax, "service": service,
             "total": round(taxable + tax + service, 2), "status": "Placed"}
    data["orders"].append(order)
    print_bill(order)


def update_order(data):
    order = find_record(data["orders"], "id", ask_integer("Order ID: "))
    if order is None or order["status"] == "Completed":
        print("Open order not found.")
        return
    for i in range(len(ORDER_STAGES) - 1):
        if order["status"] == ORDER_STAGES[i]:
            order["status"] = ORDER_STAGES[i + 1]
            print("Order status:", order["status"])
            return


def sales_report(data):
    date = ask_date("Report date: ")
    reservations = list(filter(lambda r: r["date"] == date, data["reservations"]))
    print("Reservations on date:", len(reservations))
    counts = {}
    hours = {}
    daily = 0
    monthly = 0
    completed = 0
    spending = {}
    for reservation in reservations:
        if reservation["status"] != "Cancelled":
            slot = reservation["slot"]
            hours[slot] = hours.get(slot, 0) + 1
    for order in data["orders"]:
        if order["status"] != "Completed":
            continue
        if order["date"][0:7] == date[0:7]:
            monthly += order["total"]
        if order["date"] == date:
            daily += order["total"]
            completed += 1
            reservation = find_record(data["reservations"], "id", order["reservation_id"])
            if reservation is not None:
                customer = reservation["customer_id"]
                spending[customer] = spending.get(customer, 0) + order["total"]
            for line in order["items"]:
                counts[line["name"]] = counts.get(line["name"], 0) + line["quantity"]
    print("Daily sales:", round(daily, 2), "Monthly sales:", round(monthly, 2))
    if counts:
        print("Most popular food:", sorted(counts, key=lambda n: counts[n], reverse=True)[0])
    if hours:
        print("Peak reservation slot:", sorted(hours, key=lambda h: hours[h], reverse=True)[0])
    print("Average spending per completed order:", round(daily / completed, 2) if completed else 0)
    print("Average spending per customer:", round(daily / len(spending), 2) if spending else 0)
    print("Table availability for selected date:")
    show_tables(data, date, choose(SLOTS))


def main():
    data = read_json(DATA_FILE, new_data())
    options = ["Customer management", "Reserve table", "View tables", "Search reservations",
               "Close reservation", "Manage food menu", "Place order", "Update order status",
               "Print bill", "Sales report", "Order history", "Manage tables", "Exit"]
    while True:
        choice = choose(options)
        if choice == "Customer management":
            customer_menu(data)
        elif choice == "Reserve table":
            reserve_table(data)
        elif choice == "View tables":
            date = ask_date()
            show_tables(data, date, choose(SLOTS))
        elif choice == "Search reservations":
            search_reservations(data)
        elif choice == "Close reservation":
            reservation_action(data)
        elif choice == "Manage food menu":
            manage_menu(data)
        elif choice == "Place order":
            place_order(data)
        elif choice == "Update order status":
            update_order(data)
        elif choice == "Print bill":
            order = find_record(data["orders"], "id", ask_integer("Order ID: "))
            if order:
                print_bill(order)
            else:
                print("Order not found.")
        elif choice == "Sales report":
            sales_report(data)
        elif choice == "Order history":
            show_records(data["orders"])
        elif choice == "Manage tables":
            manage_tables(data)
        write_json(DATA_FILE, data)
        if choice == "Exit":
            break


if __name__ == "__main__":
    try:
        main()
    except (ValueError, IOError) as error:
        print("Could not read or save data:", error)

