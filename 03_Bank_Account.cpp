#include <iostream>
#include <iomanip>
#include <stdexcept>
#include <string>
using namespace std;

class BankAccount {
private:
    string accountNumber;
    double balance;

public:
    BankAccount(string number, double openingBalance = 0.0)
        : accountNumber(number), balance(openingBalance) {
        if (openingBalance < 0)
            throw invalid_argument("Opening balance cannot be negative");
    }

    void deposit(double amount) {
        if (amount <= 0)
            throw invalid_argument("Deposit must be positive");
        balance += amount;
    }

    bool withdraw(double amount) {
        if (amount <= 0)
            throw invalid_argument("Withdrawal must be positive");
        if (amount > balance)
            return false;
        balance -= amount;
        return true;
    }

    double getBalance() const { return balance; }
};

int main() {
    BankAccount account("ACC1001", 5000.0);
    cout << fixed << setprecision(2);

    account.deposit(2500.0);
    cout << "Balance after deposit: " << account.getBalance() << '\n';

    if (account.withdraw(1000.0))
        cout << "Balance after withdrawal: " << account.getBalance() << '\n';
    else
        cout << "Insufficient balance\n";

    if (!account.withdraw(999999.0))
        cout << "Large withdrawal rejected; balance: " << account.getBalance() << '\n';

    try {
        account.deposit(-50.0);
    } catch (const exception& e) {
        cout << "Deposit error: " << e.what() << '\n';
    }
    return 0;
}
