import sqlite3
from datetime import datetime


connect = sqlite3.connect("Restaurant.db")
cursor =connect.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

def create_tables():
    cursor.execute("""CREATE TABLE IF NOT  EXISTS USERS( USER_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    USERNAME TEXT UNIQUE NOT NULL,
    PASSWORD TEXT NOT NULL,
    ROLE TEXT
    CHECK(ROLE IN('admin', 'staff')) NOT NULL);""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS MENU
    (ID INTEGER PRIMARY KEY AUTOINCREMENT, 
      ITEM TEXT , 
      PRICE REAL)
    """)

    cursor.execute("""CREATE TABLE IF NOT EXISTS TABLE_ORDER(ORDER_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    TABLE_NO INTEGER,
    STATUS TEXT DEFAULT 'Not Paid');
    """)

    cursor.execute("""CREATE TABLE IF NOT EXISTS ITEM_ORDER(ITEM_ROW_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    ORDER_ID INTEGER,
    ITEM_ID INTEGER,
    QUANTITY INTEGER,
    TIME TEXT,
    STATUS TEXT DEFAULT 'Not Paid',
    FOREIGN KEY(ORDER_ID) REFERENCES TABLE_ORDER(ORDER_ID),
    FOREIGN KEY(ITEM_ID) REFERENCES MENU(ID));
    """)

def register_user():
    try:
        username = input("Enter username: ")
        password = input("Enter password: ")
        role = input("Role (admin/staff): ").lower()

        if role not in ('admin', 'staff'):
            print("Invalid role ")
            return


        cursor.execute("""
            INSERT INTO USERS (USERNAME, PASSWORD, ROLE)
            VALUES (?, ?, ?)
        """, (username, password, role))

        connect.commit()
        print("Registration successful ")

    except sqlite3.IntegrityError:
        print("Username already exists ")

    except sqlite3.Error as e:
        print("Database error:", e)

def login():
    try:
        username = input("Username: ")
        password = input("Password: ")


        cursor.execute("""
            SELECT ROLE FROM USERS WHERE USERNAME=? AND PASSWORD=? """, (username, password))

        row = cursor.fetchone()

        if not row:
            print("Invalid login ")
            return

        if row[0] == "admin":
            admin_menu()
        else:
            staff_menu()

    except sqlite3.Error as e:
        print("Login error:", e)

def admin_menu():
    while True:

        try:
            option = int(input("enter your option \n 1: View menu \n 2: add item \n 3: update item \n "
                               "4: Generate Bill \n 5: total sales \n 6: cancel order \n 7: logout"))
            if option  == 1:
                view_item()
            elif option == 2:
                add_item()
            elif option == 3:
                update_item()
            elif option == 4:
                billing()
            elif option == 5:
                total_sales()
            elif option == 6:
                cancel_order()
            elif option == 7:
                break
            else:
                print("wrong password")

        except ValueError:
            print("Please enter numbers only ")
def staff_menu():

    while True:
        try:
            option = int(input("enter your option\n 1.view menu \n 2.take order \n 3.view order \n 4.logout \n"))
            if option == 1:
                view_item()
            elif option == 2:
                orders()
            elif option == 3:
                view_order()
            elif option == 4:
                break
            else:
                print("invalid option")

        except ValueError:
            print("Please enter numbers only ")

def add_item():
    item = input("enter the item")
    price = input("enter the price")
    cursor.execute("INSERT INTO MENU(ITEM, PRICE) VALUES(?,?);",(item,price))
    connect.commit()

def view_item():
    cursor.execute("SELECT * FROM MENU")
    rows = cursor.fetchall()

        # print(i)
    print("\n------ MENU LIST ------")
    print("ID   ITEM                PRICE")
    print("--------------------------------")

    for row in rows:
        print(f"{row[0]:<4} {row[1]:<18} ₹{row[2]}")

def update_item():
    item  = input("enter the item")
    price = float(input("enter the price"))
    cursor.execute("UPDATE MENU Set PRICE = ? WHERE ITEM = ? ",(price,item))
    connect.commit()
    print("Updated Successfully !")

def cancel_order():

    try:
        table = get_table_no()
        order_id = find_active_order(table)
        print("order id",order_id)
        cursor.execute("""
                UPDATE TABLE_ORDER
                SET STATUS='CANCELLED'
                WHERE ORDER_ID=? AND STATUS='Not Paid'
            """, (order_id,))

        if cursor.rowcount == 0:
            print("Order cannot be cancelled ")
            return

        cursor.execute("""
                UPDATE TABLE_ORDER
                SET STATUS='CANCELLED'
                WHERE ORDER_ID=?
            """, (order_id,))

        connect.commit()
        print("Order cancelled successfully")

    except sqlite3.Error as e:
        print("Database error:", e)

def find_active_order(table_num):
    try:
        cursor.execute("SELECT ORDER_ID FROM TABLE_ORDER WHERE TABLE_NO = ? AND STATUS = 'Not Paid'",(table_num,))
        order_id = cursor.fetchone()
        return order_id[0] if order_id else None

    except sqlite3.Error as e:
        print("Error finding order:", e)
        return None
def get_table_no():
    try:
        table_no = int(input("Enter table number: "))
        return table_no
    except ValueError:
        print("Please enter a valid number")
        return None

def orders():

    view_item()
    table = get_table_no()
    cursor.execute("INSERT INTO TABLE_ORDER (TABLE_NO) VALUES (?)", (table,))
    connect.commit()
    order_id = find_active_order(table)
    if order_id == 'None':
        order_id = cursor.lastrowid

    while True:
        try:
            item = input("enter the item id")
            quantity = int(input("enter the quantity"))
            time = time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute("""
            INSERT INTO ITEM_ORDER( ORDER_ID, ITEM_ID, QUANTITY,TIME) VALUES(?,?,?,?);""",(order_id,item,quantity,time))
            connect.commit()

            if input("Add more? (y/n): ") == "n":
               break

        except ValueError:
            print("Quantity must be a number ")
            continue
        except sqlite3.IntegrityError:
            print("Invalid ITEM ID or ORDER ID ")
            continue

def view_order():
    table = get_table_no()

    cursor.execute("INSERT INTO TABLE_ORDER (TABLE_NO) VALUES (?)", (table,))
    connect.commit()
    order_id = find_active_order(table)
    if order_id is None:

        order_id = cursor.lastrowid

    cursor.execute("SELECT MENU.ITEM,ITEM_ORDER.QUANTITY FROM ITEM_ORDER JOIN MENU  ON ITEM_ORDER.ITEM_ID = MENU.ID WHERE ITEM_ORDER.ORDER_ID = ?",(order_id,))

    rows = cursor.fetchall()

    print("\nORDER LIST")
    print("--------------------------------")
    for row in rows:
        print(f"Order Item: {row[0]},  Quantity: {row[1]}")
    print("--------------------------------")


def generate_bill(order_id,table):
    print("\n==============================")
    print("        RESTAURANT BILL       ")
    print("==============================")
    try:

        cursor.execute("""
           SELECT MENU.ITEM,MENU.PRICE,ITEM_ORDER.QUANTITY,(MENU.PRICE * ITEM_ORDER.QUANTITY) AS TOTAL
           FROM ITEM_ORDER JOIN MENU ON ITEM_ORDER.ITEM_ID = MENU.ID
           WHERE ITEM_ORDER.ORDER_ID = ?""", (order_id,))

        rows = cursor.fetchall()

        if not rows:
            print("No items found for this table.")
            return
        GST_RATE = 0.05  # 5%
        sub_total = 0
        for item, qty, price, total in rows:
            print(f"{item:<10} {qty:<5} ₹{price:<6} ₹{total}")
            sub_total += total

        gst_amount = sub_total * GST_RATE
        grand_total = sub_total + gst_amount

        print("--------------------------------")
        print(f"Sub Total : ₹{sub_total:.2f}")
        print(f"GST (5%)  : ₹{gst_amount:.2f}")
        print(f"Grand Total : ₹{grand_total:.2f}")
        print("--------------------------------")

        cursor.execute("""UPDATE TABLE_ORDER SET STATUS = 'Paid' WHERE ORDER_ID =?
        """, (order_id,))
        connect.commit()

        print("Payment successful ! Order Closed")

    except sqlite3.Error as e:
        print("Database error during billing:", e)

def total_sales():

    try:
        cursor.execute("""
        SELECT 
            MENU.ITEM,
            MENU.PRICE,
            SUM(ITEM_ORDER.QUANTITY),
            SUM(MENU.PRICE * ITEM_ORDER.QUANTITY)
        FROM ITEM_ORDER
        JOIN MENU ON ITEM_ORDER.ITEM_ID = MENU.ID
        JOIN TABLE_ORDER ON ITEM_ORDER.ORDER_ID = TABLE_ORDER.ORDER_ID
        WHERE TABLE_ORDER.STATUS = 'Paid'
        GROUP BY MENU.ID, MENU.ITEM, MENU.PRICE
        """)

        rows = cursor.fetchall()

        if not rows:
            print("No sales yet.")
        else:
            print("\n==========================================")
            print("        RESTAURANT TOTAL BILL               ")
            print("=============================================")
            print(f"{'Item':15}{'Price':10}{'Qty':10}{'Amount'}")
            print("-" * 50)

            grand_total = 0

            for item, price, qty, amount in rows:
                print(f"{item:15}₹{price:<9}{qty:<10}₹{amount:.2f}")
                grand_total += amount

            print("-" * 50)
            print(f"{'GRAND TOTAL':35}₹{grand_total:.2f}")

    except sqlite3.Error as e:
        print("Database error during billing:", e)

def billing():
    table = get_table_no()
    order_id = find_active_order(table)

    if order_id:
        generate_bill(order_id, table)
    else:
        print("No active order for this table.")

def main():
    create_tables()

    while True:
        print( "\n=======WELCOME TO RESTAURANT MANAGEMENT SYSTEM==============\n")
        try:
            choice = int(input("Select your option \n 1.Login \n 2.Register \n 4.exit "))
            if choice == 1:
                login()

            elif choice == 2:
                register_user()

            elif choice == 3:
                print("\n  Thank you for visiting!")
                break
            else:
                print("wrong choice")

        except ValueError:
            print("Please enter numbers only ")


main()