from storage import *

CROP_FILE = "crops.csv"
EXPENSE_FILE = "expenses.json"
FIELDS = ["id", "name", "season", "area", "expected", "actual", "price"]
EXPENSE_TYPES = ["Seeds", "Fertilizers", "Pesticides", "Labour", "Other"]


def find_crop(crops, crop_id):
    for crop in crops:
        if crop["id"].lower() == crop_id.lower():
            return crop
    return None


def crop_details():
    return {
        "name": ask_text("Crop name: "),
        "season": ask_text("Season: "),
        "area": ask_number("Land area (hectares): ", 0.01),
        "expected": ask_number("Expected total yield (kg): "),
        "actual": ask_number("Actual total yield (kg): "),
        "price": ask_number("Sale price per kg: ")
    }


def add_crop(crops):
    crop_id = ask_text("Crop ID: ")
    if find_crop(crops, crop_id):
        print("Crop ID already exists.")
        return
    crop = crop_details()
    crop["id"] = crop_id
    crops.append(crop)
    print("Crop added.")


def search_crop(crops):
    query = ask_text("Crop ID or name: ").lower()
    show_records(list(filter(lambda c: query in c["id"].lower() or query in c["name"].lower(), crops)))


def update_crop(crops):
    crop = find_crop(crops, ask_text("Crop ID: "))
    if crop is None:
        print("Crop not found.")
        return
    details = crop_details()
    for field in details:
        crop[field] = details[field]
    print("Crop updated.")


def delete_crop(crops, expenses):
    crop = find_crop(crops, ask_text("Crop ID: "))
    if crop is None:
        print("Crop not found.")
        return
    if input("Delete crop and its expenses? (yes/no): ").strip().lower() == "yes":
        crop_id = crop["id"].lower()
        crops.remove(crop)
        expenses[:] = list(filter(lambda e: e["crop_id"].lower() != crop_id, expenses))
        print("Crop deleted.")


def season_view(crops):
    season = ask_text("Season: ").lower()
    show_records(list(filter(lambda c: c["season"].lower() == season, crops)))


def add_expense(crops, expenses):
    crop = find_crop(crops, ask_text("Crop ID: "))
    if crop is None:
        print("Crop not found.")
        return
    highest = 0
    for expense in expenses:
        if expense["id"] > highest:
            highest = expense["id"]
    expense = {"id": highest + 1, "crop_id": crop["id"], "type": choose(EXPENSE_TYPES),
               "date": ask_date(), "amount": ask_number("Amount: ")}
    expenses.append(expense)
    print("Expense recorded. ID:", expense["id"])


def update_expense(expenses):
    expense_id = ask_integer("Expense ID: ")
    for expense in expenses:
        if expense["id"] == expense_id:
            expense["type"] = choose(EXPENSE_TYPES)
            expense["date"] = ask_date()
            expense["amount"] = ask_number("Amount: ")
            print("Expense updated.")
            return
    print("Expense not found.")


def total_expenses(expenses, crop_id):
    total = 0
    for expense in expenses:
        if expense["crop_id"].lower() == crop_id.lower():
            total += float(expense["amount"])
    return total


def crop_finances(crops, expenses):
    for crop in crops:
        cost = total_expenses(expenses, crop["id"])
        production = float(crop["actual"])
        revenue = production * float(crop["price"])
        unit_cost = cost / production if production > 0 else None
        print(crop["id"], crop["name"], "Expenses:", round(cost, 2),
              "Profit/Loss:", round(revenue - cost, 2))
        if unit_cost is None:
            print("Cost per kg: unavailable (no production)")
        else:
            print("Cost per kg:", round(unit_cost, 2))


def analytics(crops, expenses):
    if not crops:
        print("No crops registered.")
        return
    ranked = sorted(crops, key=lambda c: float(c["actual"]), reverse=True)
    print("Top 3 by production:")
    show_records(ranked[:3])
    print("Total expenses:", round(sum(float(e["amount"]) for e in expenses), 2))
    profits = []
    seasons = set()
    total_yield = 0
    for crop in crops:
        production = float(crop["actual"])
        total_yield += production
        profit = production * float(crop["price"]) - total_expenses(expenses, crop["id"])
        profits.append({"name": crop["name"], "profit": profit})
        seasons.add(crop["season"].lower())
        print(crop["name"], "Expected kg:", crop["expected"], "Actual kg:", crop["actual"])
    best = sorted(profits, key=lambda p: p["profit"], reverse=True)[0]
    print("Highest profit:", best["name"], round(best["profit"], 2))
    print("Average production per crop:", round(total_yield / len(crops), 2))
    for season in sorted(seasons):
        total = 0
        for crop in crops:
            if crop["season"].lower() == season:
                total += float(crop["actual"])
        print(season, "Production kg:", round(total, 2))
    print("Highest expenses:")
    show_records(sorted(crops, key=lambda c: total_expenses(expenses, c["id"]), reverse=True)[:1])


def write_report(crops, expenses):
    with open("agri_report.txt", "w", encoding="utf-8") as file:
        file.write("Total crops: " + str(len(crops)) + "\n")
        production = 0
        for crop in crops:
            production += float(crop["actual"])
            cost = total_expenses(expenses, crop["id"])
            profit = float(crop["actual"]) * float(crop["price"]) - cost
            file.write(crop["name"] + " Expenses: " + str(round(cost, 2))
                       + " Profit/Loss: " + str(round(profit, 2)) + "\n")
        file.write("Production kg: " + str(production) + "\n")
        file.write("Expenses: " + str(sum(float(e["amount"]) for e in expenses)) + "\n")
    print("agri_report.txt generated.")


def main():
    crops = read_csv(CROP_FILE, FIELDS)
    expenses = read_json(EXPENSE_FILE, [])
    options = ["Add crop", "View crops", "Search crop", "Update crop", "Delete crop",
               "Season view", "Add expense", "View expenses", "Update expense",
               "Crop finances", "Analytics", "Generate report", "Exit"]
    while True:
        choice = choose(options)
        if choice == "Add crop":
            add_crop(crops)
        elif choice == "View crops":
            show_records(crops)
        elif choice == "Search crop":
            search_crop(crops)
        elif choice == "Update crop":
            update_crop(crops)
        elif choice == "Delete crop":
            delete_crop(crops, expenses)
        elif choice == "Season view":
            season_view(crops)
        elif choice == "Add expense":
            add_expense(crops, expenses)
        elif choice == "View expenses":
            show_records(expenses)
        elif choice == "Update expense":
            update_expense(expenses)
        elif choice == "Crop finances":
            crop_finances(crops, expenses)
        elif choice == "Analytics":
            analytics(crops, expenses)
        elif choice == "Generate report":
            write_report(crops, expenses)
        write_csv(CROP_FILE, FIELDS, crops)
        write_json(EXPENSE_FILE, expenses)
        if choice == "Exit":
            break


if __name__ == "__main__":
    try:
        main()
    except (ValueError, IOError) as error:
        print("Could not read or save data:", error)

