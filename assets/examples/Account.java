public class Account {
    private String owner;
    private int balance;

    public Account(String owner, int balance) {
        this.owner = owner;
        this.balance = balance;
    }

    public boolean withdraw(int amount) {
        if (amount > balance) {
            return false;
        }
        balance -= amount;
        return true;
    }

    public int getBalance() {
        return balance;
    }

    public static void main(String[] args) {
        Account a = new Account("Kiss Anna", 10000);
        boolean r1 = a.withdraw(3000);
        boolean r2 = a.withdraw(20000);
        int r3 = a.getBalance();
    }
}
