import json
import datetime
import os

# Simple Banking System


class BankAccount:
    """Simple bank account class"""
    
    def __init__(self, account_number: str, account_holder: str, pin: str, initial_balance: float = 0.0):
        self.account_number = account_number
        self.account_holder = account_holder
        self.pin = pin  # Simplified - no hashing
        self.balance = initial_balance
        self.transactions = []
        self.created_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    def verify_pin(self, pin: str) -> bool:
        """Verify PIN"""
        return self.pin == pin
    
    def deposit(self, amount: float) -> bool:
        """Deposit money"""
        if amount <= 0:
            print("Amount must be positive")
            return False
        
        self.balance += amount
        self.transactions.append({
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "type": "Deposit",
            "amount": amount,
            "balance": self.balance
        })
        return True
    
    def withdraw(self, amount: float) -> bool:
        """Withdraw money"""
        if amount <= 0:
            print("Amount must be positive")
            return False
        
        if amount > self.balance:
            print("Insufficient funds")
            return False
        
        self.balance -= amount
        self.transactions.append({
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "type": "Withdrawal",
            "amount": -amount,
            "balance": self.balance
        })
        return True
    
    def get_balance(self) -> float:
        """Get current balance"""
        return self.balance
    
    def show_transactions(self):
        """Show recent transactions"""
        if not self.transactions:
            print("No transactions found")
            return
        
        print("\nRecent Transactions:")
        print("-" * 50)
        for txn in self.transactions[-5:]:
            print(f"{txn['date']} | {txn['type']} | ${txn['amount']:.2f} | Balance: ${txn['balance']:.2f}")
    
    def to_dict(self):
        """Convert to dictionary for saving"""
        return {
            "account_number": self.account_number,
            "account_holder": self.account_holder,
            "pin": self.pin,
            "balance": self.balance,
            "transactions": self.transactions,
            "created_date": self.created_date
        }


class BankingSystem:
    """Simple banking system"""
    
    def __init__(self, data_file: str = "banking_data.json"):
        self.data_file = data_file
        self.accounts = {}
        self.next_account_number = 1001
        self.load_data()
    
    def create_account(self, name: str, pin: str, initial_deposit: float = 0.0):
        """Create a new account"""
        if len(pin) != 4 or not pin.isdigit():
            print("PIN must be exactly 4 digits")
            return None
        
        if initial_deposit < 0:
            print("Initial deposit cannot be negative")
            return None
        
        account_number = str(self.next_account_number)
        self.next_account_number += 1
        
        account = BankAccount(account_number, name, pin, initial_deposit)
        self.accounts[account_number] = account
        self.save_data()
        return account_number
    
    def login(self, account_number: str, pin: str):
        """Login to account"""
        account = self.accounts.get(account_number)
        if account and account.verify_pin(pin):
            return account
        return None
    
    def transfer_money(self, from_acc: str, to_acc: str, amount: float, pin: str) -> bool:
        """Transfer money between accounts"""
        from_account = self.login(from_acc, pin)
        if not from_account:
            print("Invalid source account or PIN")
            return False
        
        to_account = self.accounts.get(to_acc)
        if not to_account:
            print("Destination account not found")
            return False
        
        if from_account.withdraw(amount):
            to_account.deposit(amount)
            self.save_data()
            print(f"${amount:.2f} transferred successfully")
            return True
        return False
    
    def save_data(self):
        """Save data to file"""
        data = {
            "next_account_number": self.next_account_number,
            "accounts": {num: acc.to_dict() for num, acc in self.accounts.items()}
        }
        
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_data(self):
        """Load data from file"""
        if not os.path.exists(self.data_file):
            return
        
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
            
            self.next_account_number = data.get("next_account_number", 1001)
            
            for acc_num, acc_data in data.get("accounts", {}).items():
                # Handle old format with pin_hash by skipping those accounts
                if "pin_hash" in acc_data:
                    print(f"Skipping old format account {acc_num}")
                    continue
                    
                account = BankAccount(
                    acc_data["account_number"],
                    acc_data["account_holder"],
                    acc_data["pin"],
                    acc_data["balance"]
                )
                account.transactions = acc_data.get("transactions", [])
                account.created_date = acc_data.get("created_date", "")
                self.accounts[acc_num] = account
        
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def show_all_accounts(self):
        """Show all accounts (admin)"""
        if not self.accounts:
            print("No accounts found")
            return
        
        print("\nAll Accounts:")
        print("-" * 60)
        for acc in self.accounts.values():
            print(f"Account: {acc.account_number} | Name: {acc.account_holder} | Balance: ${acc.balance:.2f}")


def create_account(bank):
    """Create a new account"""
    print("\n--- Create New Account ---")
    name = input("Enter your name: ")
    pin = input("Enter 4-digit PIN: ")
    
    try:
        initial_deposit = float(input("Enter initial deposit: $"))
    except ValueError:
        print("Invalid amount")
        return
    
    account_number = bank.create_account(name, pin, initial_deposit)
    if account_number:
        print(f"\nAccount created successfully!")
        print(f"Your account number: {account_number}")
        print(f"Please remember your account number and PIN.")
    
    input("\nPress Enter to continue...")


def login_account(bank):
    """Login to account"""
    print("\n--- Login ---")
    account_number = input("Account Number: ")
    pin = input("PIN: ")
    
    account = bank.login(account_number, pin)
    if not account:
        print("Invalid account number or PIN")
        input("Press Enter to continue...")
        return
    
    # Account menu loop
    while True:
        print(f"\n--- Welcome {account.account_holder} ---")
        print(f"Account: {account.account_number}")
        print(f"Balance: ${account.balance:.2f}")
        print("\n1. Check Balance")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Transaction History")
        print("5. Logout")
        
        choice = input("\nChoose option (1-5): ")
        
        if choice == "1":
            print(f"\nCurrent Balance: ${account.balance:.2f}")
        
        elif choice == "2":
            try:
                amount = float(input("\nEnter deposit amount: $"))
                if account.deposit(amount):
                    bank.save_data()
                    print(f"${amount:.2f} deposited successfully!")
                    print(f"New balance: ${account.balance:.2f}")
            except ValueError:
                print("Invalid amount")
        
        elif choice == "3":
            try:
                amount = float(input("\nEnter withdrawal amount: $"))
                if account.withdraw(amount):
                    bank.save_data()
                    print(f"${amount:.2f} withdrawn successfully!")
                    print(f"New balance: ${account.balance:.2f}")
            except ValueError:
                print("Invalid amount")
        
        elif choice == "4":
            account.show_transactions()
        
        elif choice == "5":
            print("Logged out successfully")
            break
        
        else:
            print("Invalid choice")
        
        if choice in ['1', '2', '3', '4']:
            input("\nPress Enter to continue...")


def transfer_money(bank):
    """Transfer money between accounts"""
    print("\n--- Money Transfer ---")
    from_account = input("Your account number: ")
    pin = input("Your PIN: ")
    to_account = input("Destination account number: ")
    
    try:
        amount = float(input("Transfer amount: $"))
    except ValueError:
        print("Invalid amount")
        input("Press Enter to continue...")
        return
    
    if bank.transfer_money(from_account, to_account, amount, pin):
        print("Transfer completed successfully!")
    else:
        print("Transfer failed!")
    
    input("Press Enter to continue...")


def admin_view(bank):
    """Admin view of all accounts"""
    admin_pin = input("\nEnter admin PIN (default: 9999): ")
    if admin_pin != "9999":
        print("Access denied")
        input("Press Enter to continue...")
        return
    
    bank.show_all_accounts()
    input("\nPress Enter to continue...")


def main():
    """Main banking system"""
    bank = BankingSystem()
    
    print("\n=== Simple Banking System ===")
    print("Welcome to EasyBank!\n")
    
    while True:
        print("\nMain Menu:")
        print("1. Create Account")
        print("2. Login")
        print("3. Transfer Money")
        print("4. Admin View")
        print("5. Exit")
        
        choice = input("\nChoose option (1-5): ").strip()
        
        if choice == "1":
            create_account(bank)
        elif choice == "2":
            login_account(bank)
        elif choice == "3":
            transfer_money(bank)
        elif choice == "4":
            admin_view(bank)
        elif choice == "5":
            print("Thank you for using EasyBank!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
    