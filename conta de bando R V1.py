import getpass

class BankAccount:
    def __init__(self, name, agency, account_number, password):
        self.name = name
        self.agency = agency
        self.account_number = account_number
        self.password = password
        self.balance = 0.0
        self.credit_limit = 0.0
        self.credit_used = 0.0
        self.pix_key = None
        self.transactions = []

    def log_transaction(self, description):
        self.transactions.append(description)

    def show_summary(self):
        sign = "POSITIVE" if self.balance >= 0 else "NEGATIVE"
        print(f"\nWelcome, {self.name}!")
        print(f"Agency: {self.agency}  Account: {self.account_number}")
        print(f"Balance: {self.balance:.2f} ({sign})")

    def deposit(self, amount):
        if amount <= 0:
            print("Invalid deposit amount.")
            return
        self.balance += amount
        desc = f"Deposit +{amount:.2f}. Balance: {self.balance:.2f}"
        self.log_transaction(desc)
        print(desc)

    def withdraw(self, amount):
        if amount <= 0:
            print("Invalid withdrawal amount.")
            return
        available = self.balance + (self.credit_limit - self.credit_used)
        if amount <= available:
            if amount <= self.balance:
                self.balance -= amount
            else:
                needed_credit = amount - self.balance
                self.balance = 0.0
                self.credit_used += needed_credit
            desc = f"Withdraw -{amount:.2f}. Balance: {self.balance:.2f}. Credit used: {self.credit_used:.2f}/{self.credit_limit:.2f}"
            self.log_transaction(desc)
            print(desc)
        else:
            print("Insufficient funds or credit for withdrawal.")

    def view_pix_key(self):
        if self.pix_key:
            print(f"Registered PIX key: {self.pix_key}")
        else:
            print("No PIX key registered.")

    def validate_pix_key(self, key: str) -> bool:
        key = key.strip()
        if '@' in key and '.' in key:
            return True
        digits = ''.join(ch for ch in key if ch.isdigit())
        if len(digits) >= 10 and len(digits) <= 14:
            return True
        if len(digits) == 11:
            return True
        return False

    def register_pix_key(self, key: str):
        if not key:
            print("Empty key is not valid.")
            return
        if self.validate_pix_key(key):
            self.pix_key = key.strip()
            desc = f"PIX key registered: {self.pix_key}"
            self.log_transaction(desc)
            print(desc)
        else:
            print("PIX key format invalid. Use an email, phone or CPF-like format.")

    def make_pix(self, key: str, amount: float, accounts_db):
        if amount <= 0:
            print("Invalid PIX amount.")
            return
        key = key.strip()
        if self.pix_key and key == self.pix_key:
            available_credit = self.credit_limit - self.credit_used
            if amount <= available_credit:
                self.balance += amount
                self.credit_used += amount
                desc = f"PIX self +{amount:.2f} using credit. Balance: {self.balance:.2f}. Credit used: {self.credit_used:.2f}/{self.credit_limit:.2f}"
                self.log_transaction(desc)
                print(desc)
            else:
                print("Not enough credit available for self-PIX.")
            return

        target = None
        for acc in accounts_db.values():
            if acc.pix_key and acc.pix_key == key:
                target = acc
                break
        if not target:
            print("Target PIX key not found.")
            return

        available = self.balance + (self.credit_limit - self.credit_used)
        if amount <= available:
            if amount <= self.balance:
                self.balance -= amount
            else:
                needed_credit = amount - self.balance
                self.balance = 0.0
                self.credit_used += needed_credit
            target.balance += amount
            desc = f"PIX -{amount:.2f} to {target.name}({target.pix_key}). Balance: {self.balance:.2f}. Credit used: {self.credit_used:.2f}/{self.credit_limit:.2f}"
            self.log_transaction(desc)
            target_desc = f"PIX +{amount:.2f} from {self.name}({self.pix_key or 'no-key'}). Balance: {target.balance:.2f}"
            target.log_transaction(target_desc)
            print(desc)
        else:
            print("Insufficient funds or credit for PIX.")

    def change_credit_limit(self, new_limit: float):
        if new_limit < 0:
            print("Credit limit must be zero or positive.")
            return
        current_debt = max(0.0, self.credit_used)
        if new_limit >= current_debt:
            self.credit_limit = new_limit
            desc = f"Credit limit changed to {self.credit_limit:.2f}"
            self.log_transaction(desc)
            print(desc)
        else:
            print("New limit cannot be lower than current credit used.")

    def change_password(self, old_password: str, new_password: str):
        if self.password != old_password:
            print("Invalid password.")
            return False
        self.password = new_password
        desc = "Password changed."
        self.log_transaction(desc)
        print(desc)
        return True

    def print_statement(self):
        print("\n--- Statement (entries and exits) ---")
        for t in self.transactions:
            print(t)


# --- Simple accounts store ---
# Key format: "agency:account"
accounts = {}

DEFAULT_PASSWORD = "0000"


def register():
    name = input("Full name: ")
    agency = input("Agency (numbers): ")
    account_number = input("Account number: ")
    key = f"{agency}:{account_number}"
    if key in accounts:
        print("Account already exists.")
        return
    acc = BankAccount(name=name, agency=agency, account_number=account_number, password=DEFAULT_PASSWORD)
    accounts[key] = acc
    print(f"Account created. Default password: {DEFAULT_PASSWORD}. Please change it after first login.")


def login():
    agency = input("Agency: ")
    account_number = input("Account number: ")
    password = getpass.getpass("Password: ")
    key = f"{agency}:{account_number}"
    account = accounts.get(key)
    if account and account.password == password:
        account.show_summary()
        account_menu(account)
    else:
        print("Invalid credentials. Returning to main menu.")


def account_menu(account: BankAccount):
    while True:
        print("\n--- Account Menu ---")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. PIX - View PIX Key")
        print("4. PIX - Register PIX Key")
        print("5. PIX - Make PIX")
        print("6. Change Credit Limit")
        print("7. Change Password")
        print("8. View Statement")
        print("9. Logout")

        choice = input("Choose option: ")
        if choice == "1":
            amount = float(input("Deposit amount: "))
            account.deposit(amount)
        elif choice == "2":
            amount = float(input("Withdraw amount: "))
            account.withdraw(amount)
        elif choice == "3":
            account.view_pix_key()
        elif choice == "4":
            new_key = input("Enter new PIX key (email/phone/CPF): ")
            account.register_pix_key(new_key)
        elif choice == "5":
            target_key = input("Target PIX key: ")
            amount = float(input("PIX amount: "))
            account.make_pix(target_key, amount, accounts)
        elif choice == "6":
            new_limit = float(input("New credit limit (0 or positive): "))
            account.change_credit_limit(new_limit)
        elif choice == "7":
            old = getpass.getpass("Current password: ")
            new = getpass.getpass("New password: ")
            account.change_password(old, new)
        elif choice == "8":
            account.print_statement()
        elif choice == "9":
            print("Logging out. You will need your current password to login next time.")
            break
        else:
            print("Invalid option.")


# --- App Loop ---

def main():
    while True:
        print("\n=== Simple Bank App ===")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        choice = input("Choose option: ")
        if choice == "1":
            register()
        elif choice == "2":
            login()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == '__main__':
    main()