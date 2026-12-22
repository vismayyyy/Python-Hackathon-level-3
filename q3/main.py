from storage import *

DATA_FILE = "laundry.json"
STATUSES = ["Received", "Processing", "Ready", "Delivered", "Cancelled"]
PAYMENTS = ["Paid", "Unpaid", "Partially Paid"]


def new_data():
    return {
        "customers": [], "orders": [],
        "clothing_rates": {"Shirt": 30, "Pant": 40, "Saree": 80, "Bedsheet": 60, "Other": 50},
        "service_rates": {"Washing": 1, "Ironing": 0.5, "Dry Cleaning": 2, "Premium Cleaning": 2.5}
    }


def find_customer(customers, customer_id):
    for customer in customers:
        if customer["id"].lower() == customer_id.lower():
            return customer
    return None


def customer_details():
    return {"name": ask_text("Customer name: "), "phone": ask_text("Phone: "),
            "address": ask_text("Address: ")}


def add_customer(customers):
    customer_id = ask_text("Customer ID: ")
    if find_customer(customers, customer_id):
        print("Customer already exists.")
        return
    customer = customer_details()
    customer["id"] = customer_id
    customers.append(customer)
    print("Customer added.")


def change_customer(customers, orders):
    customer = find_customer(customers, ask_text("Customer ID: "))
    if customer is None:
        print("Customer not found.")
        return
    action = choose(["Update", "Delete"])
    if action == "Update":
        details = customer_details()
        for field in details:
            customer[field] = details[field]
        print("Customer updated.")
    else:
        if input("Delete customer? (yes/no): ").strip().lower() == "yes":
            customers.remove(customer)
            print("Customer deleted. Previous orders retain their details.")


def rate_menu(rates):
    names = []
    for name in rates:
        names.append(name + " (" + str(rates[name]) + ")")
    selected = choose(names)
    for name in rates:
        if selected == name + " (" + str(rates[name]) + ")":
            return name


def create_order(data):
    customer = find_customer(data["customers"], ask_text("Customer ID: "))
    if customer is None:
        print("Customer not found.")
        return
    highest = 100
    for order in data["orders"]:
        if order["id"] > highest:
            highest = order["id"]
    date = ask_date("Order date (YYYY-MM-DD): ")
    service = rate_menu(data["service_rates"])
    lines = []
    subtotal = 0
    quantity = 0
    while True:
        clothing = rate_menu(data["clothing_rates"])
        count = ask_integer("Quantity: ")
        rate = float(data["clothing_rates"][clothing]) * float(data["service_rates"][service])
        amount = round(rate * count, 2)
        lines.append({"clothing": clothing, "quantity": count, "rate": rate, "amount": amount})
        subtotal += amount
        quantity += count
        if input("Add another clothing item? (yes/no): ").strip().lower() != "yes":
            break
    regular = 0
    for order in data["orders"]:
        if order["customer_id"].lower() == customer["id"].lower() and order["status"] == "Delivered":
            regular += 1
    discount_rate = 0
    if quantity >= 10:
        discount_rate = 0.10
    elif regular >= 3:
        discount_rate = 0.05
    discount = round(subtotal * discount_rate, 2)
    express = 0
    if input("Express delivery? (yes/no): ").strip().lower() == "yes":
        express = round((subtotal - discount) * 0.15, 2)
    total = round(subtotal - discount + express, 2)
    order = {"id": highest + 1, "customer_id": customer["id"], "name": customer["name"],
             "phone": customer["phone"], "address": customer["address"], "date": date,
             "service": service, "items": lines, "subtotal": subtotal, "discount": discount,
             "express": express, "total": total, "paid": 0, "payment": "Unpaid", "status": "Received"}
    data["orders"].append(order)
    print("Order ID:", order["id"])
    print_bill(order)


def print_bill(order):
    print("\nLAUNDRY BILL")
    print("Order:", order["id"], "Customer:", order["name"], "Date:", order["date"])
    print("Service:", order["service"])
    for line in order["items"]:
        print(line["clothing"], line["quantity"], "x", line["rate"], "=", line["amount"])
    print("Subtotal:", round(order["subtotal"], 2), "Discount:", order["discount"])
    print("Express charge:", order["express"], "Total:", order["total"])
    print("Paid:", order["paid"], "Payment status:", order["payment"], "Order status:", order["status"])


def find_order(orders):
    order_id = ask_integer("Order ID: ")
    for order in orders:
        if order["id"] == order_id:
            return order
    print("Order not found.")
    return None


def update_status(orders):
    order = find_order(orders)
    if order is None or order["status"] in ["Delivered", "Cancelled"]:
        print("No open order selected.")
        return
    status = choose(STATUSES[1:])
    if status == "Cancelled":
        if order["paid"] > 0:
            print("Cannot cancel a paid order. Settle the payment first.")
            return
    elif STATUSES.index(status) != STATUSES.index(order["status"]) + 1:
        print("Move to the next processing stage.")
        return
    order["status"] = status
    print("Status updated.")


def record_payment(orders):
    order = find_order(orders)
    if order is None or order["status"] == "Cancelled":
        return
    balance = round(order["total"] - order["paid"], 2)
    if balance <= 0:
        print("Already paid.")
        return
    amount = ask_number("Payment amount: ", 0.01)
    if amount > balance:
        print("Payment exceeds balance.")
        return
    order["paid"] = round(order["paid"] + amount, 2)
    if order["paid"] >= order["total"]:
        order["payment"] = "Paid"
    else:
        order["payment"] = "Partially Paid"
    print("Payment recorded.")


def search_orders(orders):
    field = choose(["Order ID", "Customer ID", "Phone"])
    query = ask_text("Search value: ").lower()
    matches = []
    for order in orders:
        key = "id"
        if field == "Customer ID":
            key = "customer_id"
        elif field == "Phone":
            key = "phone"
        if str(order[key]).lower() == query:
            matches.append(order)
    show_records(matches)


def day_number(date):
    year = int(date[0:4])
    month = int(date[5:7])
    day = int(date[8:10])
    previous = year - 1
    total = 365 * previous + previous // 4 - previous // 100 + previous // 400
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 400 == 0 or (year % 4 == 0 and year % 100 != 0):
        days[1] = 29
    for i in range(month - 1):
        total += days[i]
    return total + day


def business_report(orders):
    period = choose(["Daily", "Weekly", "Monthly", "Custom period"])
    start = ask_date("Date (or first date of period): ")
    end = start
    if period == "Custom period":
        end = ask_date("End date: ")
        if end < start:
            print("End date must follow start date.")
            return
    selected = []
    for order in orders:
        date = order["date"]
        if period == "Daily":
            included = date == start
        elif period == "Weekly":
            included = 0 <= day_number(date) - day_number(start) < 7
        elif period == "Monthly":
            included = date[0:7] == start[0:7]
        else:
            included = start <= date <= end
        if included:
            selected.append(order)
    revenue = 0
    services = {}
    customers = {}
    pending = 0
    completed = 0
    cancelled = 0
    for order in selected:
        if order["status"] == "Cancelled":
            cancelled += 1
            continue
        revenue += order["paid"]
        service = order["service"]
        services[service] = services.get(service, 0) + 1
        customer = order["customer_id"]
        customers[customer] = customers.get(customer, 0) + 1
        if order["status"] == "Delivered":
            completed += 1
        else:
            pending += 1
    print("Orders received:", len(selected), "Revenue collected:", round(revenue, 2))
    print("Pending:", pending, "Completed:", completed, "Cancelled:", cancelled)
    print("Service counts:", services)
    if services:
        print("Most requested service:", sorted(services, key=lambda s: services[s], reverse=True)[0])
    print("Customer order counts:", customers)
    print("Frequent customers (2 or more):")
    for customer in customers:
        if customers[customer] >= 2:
            print(customer, customers[customer])
    active = pending + completed
    if active:
        total = 0
        for order in selected:
            if order["status"] != "Cancelled":
                total += order["total"]
        print("Average order value:", round(total / active, 2))


def main():
    data = read_json(DATA_FILE, new_data())
    options = ["Add customer", "Update or delete customer", "Search customer", "Create order",
               "Search orders", "View orders", "Update order status", "Record payment",
               "Print bill", "View rates", "Business report", "Exit"]
    while True:
        choice = choose(options)
        if choice == "Add customer":
            add_customer(data["customers"])
        elif choice == "Update or delete customer":
            change_customer(data["customers"], data["orders"])
        elif choice == "Search customer":
            customer = find_customer(data["customers"], ask_text("Customer ID: "))
            print(customer if customer else "Customer not found.")
        elif choice == "Create order":
            create_order(data)
        elif choice == "Search orders":
            search_orders(data["orders"])
        elif choice == "View orders":
            show_records(data["orders"])
        elif choice == "Update order status":
            update_status(data["orders"])
        elif choice == "Record payment":
            record_payment(data["orders"])
        elif choice == "Print bill":
            order = find_order(data["orders"])
            if order:
                print_bill(order)
        elif choice == "View rates":
            print(data["clothing_rates"], data["service_rates"])
        elif choice == "Business report":
            business_report(data["orders"])
        write_json(DATA_FILE, data)
        if choice == "Exit":
            break


if __name__ == "__main__":
    try:
        main()
    except (ValueError, IOError) as error:
        print("Could not read or save data:", error)

