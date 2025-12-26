import mysql.connector

cnx = mysql.connector.connect(
    host="yourhost",
    user="username",
    password="user-password",
    database="user_DB"
)


def get_item_price(food_item):
    cursor = cnx.cursor()
    cursor.execute(
        "SELECT price FROM food_items WHERE name = %s",
        (food_item,)
    )
    result = cursor.fetchone()
    cursor.close()
    return result[0] if result else 0


def insert_order_item(food_item, quantity, order_id):
    try:
        cursor = cnx.cursor()
        cursor.callproc("insert_order_item", (food_item, quantity, order_id))
        cnx.commit()
        cursor.close()
        return 1
    except:
        cnx.rollback()
        return -1


def insert_order_tracking(order_id, status):
    cursor = cnx.cursor()
    cursor.execute(
        "INSERT INTO order_tracking (order_id, status) VALUES (%s, %s)",
        (order_id, status)
    )
    cnx.commit()
    cursor.close()


def get_total_order_price(order_id):
    cursor = cnx.cursor()
    cursor.execute(f"SELECT get_total_order_price({order_id})")
    result = cursor.fetchone()[0]
    cursor.close()
    return result


def get_next_order_id():
    cursor = cnx.cursor()
    cursor.execute("SELECT MAX(order_id) FROM orders")
    result = cursor.fetchone()[0]
    cursor.close()
    return 1 if result is None else result + 1


def get_order_status(order_id):
    cursor = cnx.cursor()
    cursor.execute(
        "SELECT status FROM order_tracking WHERE order_id = %s",
        (order_id,)
    )
    result = cursor.fetchone()
    cursor.close()
    return result[0] if result else None
