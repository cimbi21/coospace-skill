class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance

    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, amount):
        if amount < 0:
            return
        self._balance = amount

    def deposit(self, amount):
        self._balance += amount

    def withdraw(self, amount):
        if amount > self._balance:
            return False
        self._balance -= amount
        return True


account = BankAccount("Kovács Péter", 10000)

account.deposit(5000)
eredmeny1 = account.withdraw(3000)
eredmeny2 = account.withdraw(20000)
eredmeny3 = account.balance
account.balance = -500
eredmeny4 = account.balance
