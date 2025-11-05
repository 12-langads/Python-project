import customtkinter as ctk
from tkinter import messagebox
from banking_operations import *
from tkinter import ttk

# --------------------------
# GUI CLASS
# --------------------------
class BankingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🏦 LordKars Bank System")
        self.geometry("700x500")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.user = None
        self.create_login_page()

    # ---------------- LOGIN PAGE ----------------
    def create_login_page(self):
        self.clear_frame()

        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(pady=50, padx=50, fill="both", expand=True)

        ctk.CTkLabel(frame, text="🏦 Welcome to my Bank", font=("Arial", 22, "bold")).pack(pady=25)
        self.email_entry = ctk.CTkEntry(frame, placeholder_text="Email", width=300)
        self.email_entry.pack(pady=10)
        self.password_entry = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=300)
        self.password_entry.pack(pady=10)

        ctk.CTkButton(frame, text="Login", width=200, command=self.login_user).pack(pady=10)
        ctk.CTkButton(frame, text="Create Account", width=200, command=self.create_register_page).pack(pady=5)

    # ---------------- REGISTER PAGE ----------------
    def create_register_page(self):
        self.clear_frame()

        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(pady=30, padx=50, fill="both", expand=True)

        ctk.CTkLabel(frame, text="🆕 Register New Account", font=("Arial", 20, "bold")).pack(pady=20)

        self.reg_name = ctk.CTkEntry(frame, placeholder_text="Full Name", width=300)
        self.reg_name.pack(pady=5)
        self.reg_email = ctk.CTkEntry(frame, placeholder_text="Email", width=300)
        self.reg_email.pack(pady=5)
        self.reg_password = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=300)
        self.reg_password.pack(pady=5)
        self.reg_balance = ctk.CTkEntry(frame, placeholder_text="Initial Deposit (₹)", width=300)
        self.reg_balance.pack(pady=5)

        ctk.CTkButton(frame, text="Create Account", width=200, command=self.register_user).pack(pady=15)
        ctk.CTkButton(frame, text="Back to Login", width=200, command=self.create_login_page).pack()

    # ---------------- DASHBOARD PAGE ----------------
    def create_dashboard_page(self):
        self.clear_frame()
        top_frame = ctk.CTkFrame(self, height=70, corner_radius=10)
        top_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(top_frame, text=f"Welcome, {self.user['name']}!", font=("Arial", 20, "bold")).pack(side="left", padx=20)
        ctk.CTkButton(top_frame, text="Logout", width=100, command=self.logout_user).pack(side="right", padx=10)
        ctk.CTkButton(top_frame, text="Delete Account", width=130, fg_color="red", hover_color="#b30000", command=self.delete_account).pack(side="right", padx=10)

        # Balance display
        self.balance_label = ctk.CTkLabel(self, text="", font=("Arial", 18, "bold"))
        self.balance_label.pack(pady=5)
        self.update_balance_label()

        # Operation Buttons
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="💰 Deposit", width=140, command=self.deposit_money).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btn_frame, text="💸 Withdraw", width=140, command=self.withdraw_money).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btn_frame, text="📜 Refresh Transactions", width=200, command=self.load_transactions).grid(row=0, column=2, padx=10)

        # Transaction table
        table_frame = ctk.CTkFrame(self, corner_radius=10)
        table_frame.pack(pady=15, padx=20, fill="both", expand=True)

        self.tree = ttk.Treeview(table_frame, columns=("Type", "Amount", "Date"), show="headings")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Amount", text="Amount (₹)")
        self.tree.heading("Date", text="Timestamp")
        self.tree.pack(fill="both", expand=True)

        self.load_transactions()

    # ---------------- FUNCTIONALITY ----------------
    def login_user(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        user = login_customer(email, password)
        if user:
            self.user = user
            self.create_dashboard_page()
        else:
            messagebox.showerror("Error", "Invalid login credentials.")

    def register_user(self):
        try:
            name = self.reg_name.get().strip()
            email = self.reg_email.get().strip()
            password = self.reg_password.get().strip()
            balance = float(self.reg_balance.get().strip())

            create_customer(name, email, password, balance)
            messagebox.showinfo("Success", "Account created successfully!")
            self.create_login_page()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def deposit_money(self):
        try:
            amt = float(ctk.CTkInputDialog(text="Enter deposit amount (₹):", title="Deposit").get_input())
            deposit_money(self.user['id'], amt)
            self.update_balance_label()
            self.load_transactions()
            messagebox.showinfo("Success", f"Deposited ₹{amt:.2f} successfully!")
        except:
            pass

    def withdraw_money(self):
        try:
            amt = float(ctk.CTkInputDialog(text="Enter withdrawal amount (₹):", title="Withdraw").get_input())
            withdraw_money(self.user['id'], amt)
            self.update_balance_label()
            self.load_transactions()
        except:
            pass

    def update_balance_label(self):
        balance = check_balance(self.user['id'])
        if balance is not None:
            self.balance_label.configure(text=f"💰 Current Balance: ₹{balance:.2f}")

    def load_transactions(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT type, amount, timestamp FROM transactions WHERE customer_id=%s ORDER BY timestamp DESC", (self.user['id'],))
        transactions = cursor.fetchall()
        conn.close()

        for txn in transactions:
            self.tree.insert("", "end", values=(txn["type"].title(), f"{txn['amount']:.2f}", str(txn["timestamp"])))

    def logout_user(self):
        self.user = None
        messagebox.showinfo("Logout", "You have been logged out.")
        self.create_login_page()

    def delete_account(self):
        confirm = messagebox.askyesno("Confirm", "Delete your account permanently?")
        if confirm:
            delete_customer(self.user['id'])
            messagebox.showinfo("Deleted", "Your account has been deleted.")
            self.create_login_page()

    def clear_frame(self):
        for widget in self.winfo_children():
            widget.destroy()


# Run GUI
if __name__ == "__main__":
    app = BankingApp()
    app.mainloop()