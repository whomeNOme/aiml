#include <iostream>
#include <limits>
#include <string>

class BankAccount {
    std::string accountNumber;
    long long balance = 0;  // Store money in paise.

public:
    explicit BankAccount(const std::string& number) : accountNumber(number) {}

    bool deposit(long long amount) {
        const auto capacity = std::numeric_limits<long long>::max() - balance;
        if (amount <= 0 || amount > capacity)
            return false;
        balance += amount;
        return true;
    }

    bool withdraw(long long amount) {
        if (amount <= 0 || amount > balance) return false;
        balance -= amount;
        return true;
    }

    long long getBalance() const { return balance; }
    const std::string& getAccountNumber() const { return accountNumber; }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    BankAccount account("1001");
    std::cout << "Account: " << account.getAccountNumber() << '\n';
    account.deposit(50000);
    std::cout << "Deposited 50000 paise.\n";
    account.withdraw(12500);
    std::cout << "Withdrew 12500 paise.\n";
    if (!account.withdraw(40000)) std::cout << "Withdrawal declined.\n";
    std::cout << "Balance: " << account.getBalance() << " paise\n";
}
