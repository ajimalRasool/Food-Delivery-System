import json
import os
from datetime import datetime

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

RESTAURANT_FILE = 'data/restaurants.json'
ORDER_FILE = 'data/orders.json'

# ------------------------ Order Class ------------------------
class Order:
    def __init__(self):
        self.filename = ORDER_FILE

    def place_order(self, restaurant, item, price, quantity, total_price, customer):
        try:
            with open(self.filename, 'r') as f:
                orders = json.load(f)
        except FileNotFoundError:
            orders = []

        order = {
            "restaurant": restaurant,
            "item": item,
            "quantity": quantity,
            "price": price,
            "total": total_price,
            "customer": customer,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "Pending"
        }

        orders.append(order)

        with open(self.filename, 'w') as f:
            json.dump(orders, f, indent=2)

    def view_all_orders(self):
        print("\n--- Admin Panel: All Orders ---")
        try:
            with open(self.filename, 'r') as f:
                orders = json.load(f)
        except FileNotFoundError:
            print("No orders found.")
            return

        if not orders:
            print("No orders placed yet.")
            return

        for idx, order in enumerate(orders, start=1):
            print(f"{idx}. {order['customer']} ordered {order['item']} x{order['quantity']} "
                  f"(₹{order['price']} each = ₹{order['total']}) "
                  f"from {order['restaurant']} at {order['time']} - Status: {order['status']}")

        print("\n1. Update Order Status")
        print("2. Delete an Order")
        print("3. Exit")
        choice = input("Choice: ")

        if choice == '1':
            try:
                num = int(input("Enter order number to update status: "))
                if 1 <= num <= len(orders):
                    current_status = orders[num - 1]['status']
                    print(f"Current status: {current_status}")
                    statuses = ['Pending', 'Preparing', 'Out for Delivery', 'Delivered']
                    for i, s in enumerate(statuses, start=1):
                        print(f"{i}. {s}")
                    s_choice = int(input("Select new status number: "))
                    if 1 <= s_choice <= len(statuses):
                        orders[num - 1]['status'] = statuses[s_choice - 1]
                        with open(self.filename, 'w') as f:
                            json.dump(orders, f, indent=2)
                        print("Order status updated.")
                    else:
                        print("Invalid status choice.")
                else:
                    print("Invalid order number.")
            except ValueError:
                print("Invalid input.")

        elif choice == '2':
            try:
                num = int(input("Enter order number to delete: "))
                if 1 <= num <= len(orders):
                    removed = orders.pop(num - 1)
                    with open(self.filename, 'w') as f:
                        json.dump(orders, f, indent=2)
                    print(f"Deleted order: {removed['item']} x{removed['quantity']} from {removed['restaurant']}")
                else:
                    print("Invalid order number.")
            except ValueError:
                print("Invalid input.")
        elif choice == '3':
            return
        else:
            print("Invalid choice.")


# ------------------------ User Class ------------------------
class User:
    def menu(self):
        username = input("Enter your name: ")
        self.view_restaurants(username)

    def view_restaurants(self, username):
        try:
            with open(RESTAURANT_FILE, 'r') as f:
                restaurants = json.load(f)
        except FileNotFoundError:
            print("No restaurants found.")
            return

        if not restaurants:
            print("No restaurants available.")
            return

        restaurant_names = list(restaurants.keys())
        rest_lookup = {name.lower(): name for name in restaurant_names}

        for idx, name in enumerate(restaurant_names, start=1):
            print(f"\n{idx}. {name}")
            for item, price in restaurants[name].items():
                print(f"   - {item}: ₹{price}")

        selected_restaurant = None
        while not selected_restaurant:
            rest_choice = input("\nEnter restaurant number or name to order from (or 'done' to exit): ").strip()

            if rest_choice.lower() == 'done':
                return

            if rest_choice.isdigit():
                index = int(rest_choice) - 1
                if 0 <= index < len(restaurant_names):
                    selected_restaurant = restaurant_names[index]
                else:
                    print("Restaurant not found.")
            else:
                lower_choice = rest_choice.lower()
                if lower_choice in rest_lookup:
                    selected_restaurant = rest_lookup[lower_choice]
                else:
                    print("Restaurant not found.")

        bill = 0
        items_ordered = []
        menu_items = restaurants[selected_restaurant]
        item_lookup = {item.lower(): item for item in menu_items}

        while True:
            item_input = input("Enter item name to order (or 'done' to finish): ").strip()
            if item_input.lower() == 'done':
                break

            lower_item = item_input.lower()
            if lower_item in item_lookup:
                item = item_lookup[lower_item]
                try:
                    qty = int(input(f"Enter quantity for {item}: "))
                    if qty <= 0:
                        print("Quantity must be positive.")
                        continue
                except ValueError:
                    print("Invalid quantity.")
                    continue

                price = menu_items[item]
                total_price = price * qty
                bill += total_price
                items_ordered.append((item, price, qty, total_price))
                Order().place_order(selected_restaurant, item, price, qty, total_price, username)
                print(f"Added {item} x{qty} - ₹{total_price}")
            else:
                print("Item not found.")

        if items_ordered:
            print("\n--- Bill Summary ---")
            for i, (item, price, qty, total) in enumerate(items_ordered, start=1):
                print(f"{i}. {item} x{qty} @ ₹{price} = ₹{total}")
            print(f"Total: ₹{bill}")
        else:
            print("No items ordered.")


# ------------------------ Restaurant Class ------------------------
class Restaurant:
    def __init__(self):
        self.filename = RESTAURANT_FILE

    def menu(self):
        print("\n--- Restaurant Panel ---")
        name = input("Enter your restaurant name: ")
        self.manage_menu(name)
        self.ask_delete_restaurant(name)

    def manage_menu(self, rest_name):
        try:
            with open(self.filename, 'r') as f:
                restaurants = json.load(f)
        except FileNotFoundError:
            restaurants = {}

        if rest_name not in restaurants:
            restaurants[rest_name] = {}

        while True:
            print(f"\nManaging Menu for {rest_name}")
            print("1. Add Item\n2. Delete Item\n3. View Menu\n4. Exit")
            choice = input("Choice: ")

            if choice == '1':
                item = input("Enter item name: ")
                try:
                    price = float(input("Enter price: "))
                    restaurants[rest_name][item] = price
                    print(f"{item} added with price ₹{price}.")
                except ValueError:
                    print("Invalid price.")
            elif choice == '2':
                item = input("Enter item to delete: ")
                if item in restaurants[rest_name]:
                    del restaurants[rest_name][item]
                    print(f"{item} deleted.")
                else:
                    print("Item not found.")
            elif choice == '3':
                print("Current Menu:")
                for item, price in restaurants[rest_name].items():
                    print(f" - {item} : ₹{price}")
            elif choice == '4':
                break
            else:
                print("Invalid choice.")

            with open(self.filename, 'w') as f:
                json.dump(restaurants, f, indent=2)

    def ask_delete_restaurant(self, rest_name):
        try:
            with open(self.filename, 'r') as f:
                restaurants = json.load(f)
        except FileNotFoundError:
            return

        if rest_name in restaurants:
            confirm = input(f"\nWould you like to delete your restaurant '{rest_name}'? (yes/no): ")
            if confirm.lower() == 'yes':
                del restaurants[rest_name]
                with open(self.filename, 'w') as f:
                    json.dump(restaurants, f, indent=2)
                print(f"Restaurant '{rest_name}' deleted.")
            else:
                print("Restaurant kept.")


# ------------------------ Main App ------------------------
def main():
    while True:
        print("\n--- Food Delivery System ---")
        print("1. Customer")
        print("2. Restaurant")
        print("3. Admin")
        print("4. Exit")
        choice = input("Select your role (1-4): ")

        if choice == '1':
            User().menu()
        elif choice == '2':
            Restaurant().menu()
        elif choice == '3':
            Order().view_all_orders()
        elif choice == '4':
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
