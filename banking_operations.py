import mysql.connector
from db_connection import get_connection
import bcrypt
from datetime import datetime

# -----------------------------
# ACCOUNT MANAGEMENT
# -----------------------------

def create_customer(name, email, password, initial_balance=0.0):
    """Create a new customer with hashed password."""
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO customers (name, email, password, balance)
            VALUES (%s, %s, %s, %s)
        """, (name, email, hashed_pw, initial_balance))
        conn.commit()
        print(f"✅ Customer '{name}' created successfully.")
    except mysql.connector.Error as err:
        print("❌ Error creating customer:", err)
    finally:
        conn.close()

def login_customer(email, password):
    """Authenticate user using email and password."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM customers WHERE email=%s", (email,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        print("❌ No account found with this email.")
        return None

    if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        print(f"✅ Login successful. Welcome, {user['name']}!")
        return user
    else:
        print("❌ Incorrect password.")
        return None

def delete_customer(customer_id):
    """Delete a customer and all related transactions."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM customers WHERE id = %s", (customer_id,))
        conn.commit()
        print(f"🗑️ Account ID {customer_id} deleted successfully.")
    except mysql.connector.Error as err:
        print("❌ Error deleting account:", err)
    finally:
        conn.close()

# -----------------------------
# BANKING OPERATIONS
# -----------------------------

def record_transaction(customer_id, txn_type, amount):
    """Insert a record into transactions table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO transactions (customer_id, type, amount)
        VALUES (%s, %s, %s)
    """, (customer_id, txn_type, amount))
    conn.commit()
    conn.close()

def deposit_money(customer_id, amount):
    """Deposit money and record transaction."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE customers SET balance = balance + %s WHERE id = %s", (amount, customer_id))
        conn.commit()
        record_transaction(customer_id, "deposit", amount)
        print(f"✅ Deposited ₹{amount:.2f}")
    except mysql.connector.Error as err:
        print("❌ Error depositing money:", err)
    finally:
        conn.close()

def withdraw_money(customer_id, amount):
    """Withdraw money with balance check and record transaction."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT balance FROM customers WHERE id = %s", (customer_id,))
    result = cursor.fetchone()

    if not result:
        print("❌ Account not found.")
        conn.close()
        return

    if result['balance'] < amount:
        print("❌ Insufficient funds.")
        conn.close()
        return

    cursor.execute("UPDATE customers SET balance = balance - %s WHERE id = %s", (amount, customer_id))
    conn.commit()
    conn.close()
    record_transaction(customer_id, "withdraw", amount)
    print(f"✅ Withdrawn ₹{amount:.2f}")

def check_balance(customer_id):
    """Show current account balance."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT balance FROM customers WHERE id = %s", (customer_id,))
    result = cursor.fetchone()
    conn.close()

    if result:
        print(f"💰 Current Balance: ₹{result['balance']:.2f}")
        return result['balance']
    else:
        print("❌ Account not found.")
        return None

def show_transaction_history(customer_id):
    """Display all transactions for a user."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT type, amount, timestamp FROM transactions WHERE customer_id = %s ORDER BY timestamp DESC", (customer_id,))
    transactions = cursor.fetchall()
    conn.close()

    if not transactions:
        print("📭 No transactions found.")
        return

    print("\n📜 Transaction History:")
    print("-" * 45)
    for txn in transactions:
        time_str = txn['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        print(f"{time_str} | {txn['type'].title():<8} | ₹{txn['amount']:.2f}")
    print("-" * 45)