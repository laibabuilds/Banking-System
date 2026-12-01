
import os
import json
import secrets
import hashlib
import hmac
from datetime import datetime, date

# ==========================================
# ELITE TRUST BANK - ROYAL DIGITAL BANKING
# ==========================================

GOLD = "\033[38;5;220m"
WHITE = "\033[97m"
RESET = "\033[0m"
DATA_FILE = "bank_data.json"


# ---------- DATA MANAGEMENT ----------

def load_data():
    if not os.path.exists(DATA_FILE):
        # Check for the earlier filename typo, if it exists
        old_file = "bank_data. json"
        if os.path.exists(old_file):
            with open(old_file, "r") as file:
                data = json.load(file)
            return data
        return {"accounts": []}

    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)

        if not isinstance(data, dict) or not isinstance(
            data.get("accounts"), list
        ):
            raise ValueError("Unexpected data format.")

        return data

    except (json.JSONDecodeError, ValueError):
        raise RuntimeError(
            "The existing bank data file is not valid. "
            "Please do not delete it. Ask for help before continuing."
        )


def save_data(data):
    temporary_file = DATA_FILE + ".tmp"

    with open(temporary_file, "w") as file:
        json.dump(data, file, indent=4)

    os.replace(temporary_file, DATA_FILE)


# ---------- PASSWORD SECURITY ----------

def create_password_hash(password, salt=None):
    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        200000
    )

    return salt.hex(), password_hash.hex()


def verify_password(password, account):
    salt = bytes.fromhex(account["salt"])

    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        200000
    ).hex()

    return hmac.compare_digest(
        entered_hash,
        account["password_hash"]
    )


# ---------- DESIGN / WELCOME SCREEN ----------

def welcome_screen():
    os.system("cls" if os.name == "nt" else "clear")

    print(GOLD + "=" * 58)
    print(" " * 16 + "♛ ELITE TRUST BANK ♛")
    print("=" * 58 + RESET)

    print(WHITE + "\n       Your Trust. Our Commitment. Your Future.")
    print("\n       SECURE  |  TRUSTED  |  ELITE\n")

    print(GOLD + "-" * 58 + RESET)

    print(WHITE + "\n       1. Create New Account")
    print("       2. Customer Login")
    print("       3. Exit")

    print(GOLD + "\n" + "=" * 58 + RESET)


# ---------- CREATE ACCOUNT ----------

def create_account():
    data = load_data()

    print(GOLD + "\n===== CREATE NEW ACCOUNT =====" + RESET)

    name = input("Enter your Full Name: ").strip()

    if not name:
        print("Name cannot be empty.")
        return

    cnic = input("Enter your 13-digit CNIC: ").strip()

    if not cnic.isdigit() or len(cnic) != 13:
        print("Invalid CNIC! Enter exactly 13 digits.")
        return

    for account in data["accounts"]:
        if account["cnic"] == cnic:
            print("An account with this CNIC already exists.")
            return

    password = input("Create your Password: ")

    if len(password) < 6:
        print("Password must contain at least 6 characters.")
        return

    account_number = str(
        secrets.randbelow(9000000000) + 1000000000
    )

    while any(
        acc["account_number"] == account_number
        for acc in data["accounts"]
    ):
        account_number = str(
            secrets.randbelow(9000000000) + 1000000000
        )

    salt, password_hash = create_password_hash(password)

    new_account = {
        "name": name,
        "cnic": cnic,
        "account_number": account_number,
        "salt": salt,
        "password_hash": password_hash,
        "balance": 0,
        "created_at": datetime.now().isoformat(),
        "transactions": []
    }

    data["accounts"].append(new_account)
    save_data(data)

    print(GOLD + "\nACCOUNT CREATED SUCCESSFULLY!" + RESET)
    print("Customer Name:", name)
    print("Account Number:", account_number)
    print("Opening Balance: PKR 0")


# ---------- CUSTOMER LOGIN ----------

def customer_login():
    data = load_data()

    print(GOLD + "\n===== CUSTOMER LOGIN =====" + RESET)

    name = input("Enter your Full Name: ").strip()
    password = input("Enter your Password: ")

    for account in data["accounts"]:
        if account["name"].casefold() == name.casefold():
            if verify_password(password, account):
                print(GOLD + "\nLOGIN SUCCESSFUL!" + RESET)
                print("Welcome,", account["name"])

                customer_dashboard(account)
                return

    print("\nIncorrect name or password.")


# ---------- TRANSACTION HISTORY ----------

def add_transaction(account, transaction_type, amount):
    transaction = {
        "type": transaction_type,
        "amount": amount,
        "date": datetime.now().strftime("%d-%m-%Y %I:%M %p")
    }

    account.setdefault("transactions", []).append(transaction)


def update_account(account):
    data = load_data()

    for index, saved_account in enumerate(data["accounts"]):
        if saved_account["account_number"] == account["account_number"]:
            data["accounts"][index] = account
            save_data(data)
            return

    raise RuntimeError("Account could not be found in saved data.")


# ---------- CHECK BALANCE ----------

def check_balance(account):
    print(GOLD + "\n===== ACCOUNT BALANCE =====" + RESET)
    print("Account Holder:", account["name"])
    print("Account Number:", account["account_number"])
    print("Available Balance: PKR", account["balance"])


# ---------- DEPOSIT MONEY ----------

def deposit_money(account):
    print(GOLD + "\n===== DEPOSIT MONEY =====" + RESET)

    try:
        amount = int(input("Enter deposit amount (PKR): "))

        if amount <= 0:
            print("Amount must be greater than zero.")
            return

        account["balance"] += amount

        add_transaction(account, "Deposit", amount)
        update_account(account)

        print(GOLD + "\nDEPOSIT SUCCESSFUL!" + RESET)
        print("Deposited: PKR", amount)
        print("New Balance: PKR", account["balance"])

    except ValueError:
        print("Please enter a valid whole-number amount.")


# ---------- WITHDRAW MONEY ----------

def withdraw_money(account):
    print(GOLD + "\n===== WITHDRAW MONEY =====" + RESET)

    try:
        amount = int(input("Enter withdrawal amount (PKR): "))

        if amount <= 0:
            print("Amount must be greater than zero.")
            return

        if amount > account["balance"]:
            print("Insufficient balance!")
            return

        account["balance"] -= amount

        add_transaction(account, "Withdrawal", amount)
        update_account(account)

        print(GOLD + "\nWITHDRAWAL SUCCESSFUL!" + RESET)
        print("Withdrawn: PKR", amount)
        print("Remaining Balance: PKR", account["balance"])

    except ValueError:
        print("Please enter a valid whole-number amount.")


# ---------- BANK STATEMENT ----------

def bank_statement(account):
    print(GOLD + "\n========== BANK STATEMENT ==========" + RESET)

    print("Customer:", account["name"])
    print("Account Number:", account["account_number"])
    print("Current Balance: PKR", account["balance"])

    transactions = account.get("transactions", [])

    if not transactions:
        print("\nNo transactions available.")
        return

    print("\nTransaction History:")

    print("-" * 58)

    for number, transaction in enumerate(transactions, start=1):
        print("\nTransaction:", number)
        print("Type:", transaction["type"])
        print("Amount: PKR", transaction["amount"])
        print("Date:", transaction["date"])

    print("\n" + "-" * 58)


# ---------- CREDIT SCORE & LOAN ----------

def credit_score_and_loan(account):
    print(GOLD + "\n===== CREDIT SCORE & LOAN =====" + RESET)

    transactions = account.get("transactions", [])

    deposit_count = sum(
        1 for t in transactions if t["type"] == "Deposit"
    )

    score = 500

    # Educational simulation, not a real bank credit score
    score += min(deposit_count * 10, 150)

    try:
        created = datetime.fromisoformat(
            account.get("created_at", datetime.now().isoformat())
        ).date()

        months_active = max(
            0, (date.today() - created).days // 30
        )

        score += min(months_active * 5, 100)

    except ValueError:
        pass

    if account["balance"] >= 10000:
        score += 50

    if account["balance"] >= 50000:
        score += 50

    score = min(score, 850)

    print("Customer:", account["name"])
    print("Your Credit Score:", score, "/ 850")

    if score < 550:
        loan_amount = 0
        print("\nLoan Status: Not Eligible")

    elif score < 650:
        loan_amount = 25000
        print("\nLoan Status: Eligible")

    elif score < 750:
        loan_amount = 50000
        print("\nLoan Status: Eligible")

    else:
        loan_amount = 100000
        print("\nLoan Status: Highly Eligible")

    print("Estimated Loan Eligibility: PKR", loan_amount)

    print(
        "\nNote: This is an educational credit-score simulation, "
        "not a real banking or SBP credit assessment."
    )


# ---------- CUSTOMER DASHBOARD ----------

def customer_dashboard(account):
    while True:
        print(GOLD + "\n" + "=" * 58)
        print(" " * 17 + "CUSTOMER DASHBOARD")
        print("=" * 58 + RESET)

        print(WHITE + "\nWelcome,", account["name"])

        print("\n1. Check Balance")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Bank Statement")
        print("5. Credit Score & Loan Eligibility")
        print("6. Logout")

        choice = input("\nSelect an option (1-6): ").strip()

        if choice == "1":
            check_balance(account)

        elif choice == "2":
            deposit_money(account)

        elif choice == "3":
            withdraw_money(account)

        elif choice == "4":
            bank_statement(account)

        elif choice == "5":
            credit_score_and_loan(account)

        elif choice == "6":
            print("\nYou have logged out successfully.")
            break

        else:
            print("\nInvalid option. Please try again.")


# ---------- MAIN PROGRAM ----------

def main():
    while True:
        try:
            welcome_screen()

            choice = input("\nSelect an option (1-3): ").strip()

            if choice == "1":
                create_account()
                input("\nPress Enter to continue...")

            elif choice == "2":
                customer_login()
                input("\nPress Enter to continue...")

            elif choice == "3":
                print(GOLD + "\nThank you for choosing Elite Trust Bank!" + RESET)
                print("Have a great day!")
                break

            else:
                print("\nInvalid choice. Select 1, 2, or 3.")
                input("Press Enter to continue...")

        except (OSError, RuntimeError, json.JSONDecodeError) as error:
            print("\nA data or file error occurred:")
            print(error)
            input("\nPress Enter to close the program...")
            break


if __name__ == "__main__":
    main()
