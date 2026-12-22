
import sqlite3
from datetime import datetime

# 1. Connect to SQL database
conn = sqlite3.connect("cafe.db")
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()


# 2. Original cafe menu
menu = {
    "Coffee": 25,
    "Thick Cold Coffee": 30,
    "Pizza": 100,
    "Burger": 80,
    "Tea": 15,
    "Cigarette": 15,
    "Pasta": 100,
    "Sandwich": 60,
    "Maggi": 30
}


# 3. Create database tables
def create_tables():

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS menu (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT UNIQUE NOT NULL,
        price REAL NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        order_date TEXT,
        total_amount REAL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_details (
        detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        item_name TEXT,
        quantity INTEGER,
        price REAL,
        subtotal REAL,
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
    )
    """)

    conn.commit()


# 4. Insert menu items into database
def insert_menu():

    for item, price in menu.items():
        cursor.execute("""
        INSERT OR IGNORE INTO menu (item_name, price)
        VALUES (?, ?)
        """, (item, price))

    conn.commit()


# 5. Display menu from SQL database
def display_menu():

    cursor.execute("SELECT * FROM menu")
    items = cursor.fetchall()

    print("\n========== GEZ-Z CAFE MENU ==========")

    for item in items:
        print(f"{item[0]}. {item[1]} - Rs.{item[2]:.2f}")

    print("=====================================")


# 6. Place customer order
def place_order():

    customer_name = input("\nEnter customer name: ").strip()

    if not customer_name:
        print("Customer name cannot be empty.")
        return

    order_items = []
    order_total = 0

    while True:

        display_menu()

        item_name = input("\nEnter item name: ").strip().title()

        # Get item price from SQL
        cursor.execute(
            "SELECT price FROM menu WHERE item_name = ?",
            (item_name,)
        )

        result = cursor.fetchone()

        if result:

            price = result[0]

            try:
                quantity = int(input("Enter quantity: "))

                if quantity <= 0:
                    print("Quantity must be greater than zero.")
                    continue

            except ValueError:
                print("Please enter a valid quantity.")
                continue

            subtotal = price * quantity

            order_items.append(
                (item_name, quantity, price, subtotal)
            )

            order_total += subtotal

            print(f"{item_name} added successfully!")
            print(f"Subtotal: Rs.{subtotal:.2f}")

        else:
            print("Sorry, item not available.")

        next_order = input(
            "\nDo you want to order something else? (Yes/No): "
        ).strip().lower()

        if next_order == "no":
            break

        elif next_order != "yes":
            print("Please enter Yes or No.")
            break

    # Save order in database
    if order_items:

        order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            with conn:

                cursor.execute("""
                INSERT INTO orders
                (customer_name, order_date, total_amount)
                VALUES (?, ?, ?)
                """, (customer_name, order_date, order_total))

                order_id = cursor.lastrowid

                for item in order_items:

                    cursor.execute("""
                    INSERT INTO order_details
                    (order_id, item_name, quantity, price, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                    """, (order_id, *item))

            # Print final bill
            print("\n========== GEZ-Z CAFE BILL ==========")
            print(f"Order ID: {order_id}")
            print(f"Customer: {customer_name}")
            print(f"Date: {order_date}")
            print("-------------------------------------")

            for item in order_items:
                print(
                    f"{item[0]} x {item[1]} = Rs.{item[3]:.2f}"
                )

            print("-------------------------------------")
            print(f"TOTAL BILL: Rs.{order_total:.2f}")
            print("Thank you for visiting Gez-Z Cafe!")
            print("=====================================")

        except sqlite3.Error as e:
            print("Error saving order:", e)

    else:
        print("No items ordered.")


# 7. View previous order history
def order_history():

    cursor.execute("""
    SELECT order_id, customer_name, order_date, total_amount
    FROM orders
    ORDER BY order_id DESC
    """)

    orders = cursor.fetchall()

    print("\n========== ORDER HISTORY ==========")

    if not orders:
        print("No previous orders found.")
        return

    for order in orders:

        print(f"\nOrder ID: {order[0]}")
        print(f"Customer: {order[1]}")
        print(f"Date: {order[2]}")
        print(f"Total: Rs.{order[3]:.2f}")

        cursor.execute("""
        SELECT item_name, quantity, price, subtotal
        FROM order_details
        WHERE order_id = ?
        """, (order[0],))

        details = cursor.fetchall()

        for item in details:
            print(
                f"  {item[0]} x {item[1]} "
                f"@ Rs.{item[2]:.2f} = Rs.{item[3]:.2f}"
            )


# 8. Sales report
def sales_report():

    cursor.execute("""
    SELECT COUNT(*), COALESCE(SUM(total_amount), 0)
    FROM orders
    """)

    result = cursor.fetchone()

    print("\n========== SALES REPORT ==========")
    print(f"Total Orders: {result[0]}")
    print(f"Total Sales: Rs.{result[1]:.2f}")

    cursor.execute("""
    SELECT item_name, SUM(quantity), SUM(subtotal)
    FROM order_details
    GROUP BY item_name
    ORDER BY SUM(quantity) DESC
    """)

    sales = cursor.fetchall()

    print("\nItem-wise Sales:")

    for item in sales:
        print(
            f"{item[0]} | Quantity Sold: {item[1]} "
            f"| Sales: Rs.{item[2]:.2f}"
        )


# 9. Main application
def main():

    create_tables()
    insert_menu()

    print("\nWelcome to Gez-Z Cafe!")

    while True:

        print("\n========== MAIN MENU ==========")
        print("1. Display Cafe Menu")
        print("2. Place Order")
        print("3. View Order History")
        print("4. View Sales Report")
        print("5. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            display_menu()

        elif choice == "2":
            place_order()

        elif choice == "3":
            order_history()

        elif choice == "4":
            sales_report()

        elif choice == "5":
            print("Thank you for visiting Gez-Z Cafe!")
            break

        else:
            print("Invalid choice. Please try again.")


# 10. Run application
if __name__ == "__main__":

    try:
        main()

    except sqlite3.Error as e:
        print("Database error:", e)

    finally:
        conn.close()
