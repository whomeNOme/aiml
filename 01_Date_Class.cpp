#include <iostream>
#include <iomanip>
#include <stdexcept>
using namespace std;

class Date {
private:
    int day, month, year;

    static bool isLeap(int y) {
        return (y % 4 == 0 && y % 100 != 0) || y % 400 == 0;
    }

    static int daysInMonth(int m, int y) {
        static int days[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
        if (m == 2 && isLeap(y)) return 29;
        return days[m - 1];
    }

    static const char* monthName(int m) {
        static const char* names[] = {
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        };
        return names[m - 1];
    }

    void validate(int d, int m, int y) {
        if (y < 1 || m < 1 || m > 12 || d < 1 || d > daysInMonth(m, y))
            throw invalid_argument("Invalid date");
    }

public:
    Date(int d, int m, int y) : day(d), month(m), year(y) {
        validate(day, month, year);
    }

    void setDay(int d) { validate(d, month, year); day = d; }
    void setMonth(int m) { validate(day, m, year); month = m; }
    void setYear(int y) { validate(day, month, y); year = y; }

    void print() const {
        cout << monthName(month) << ' ' << setw(2) << setfill('0') << day
             << ", " << setfill(' ') << year << '\n';
    }

    bool same(const Date& other) const {
        return day == other.day && month == other.month && year == other.year;
    }
};

int main() {
    Date d1(15, 8, 2026);
    Date d2(15, 8, 2026);

    d1.print();
    cout << "Same date? " << boolalpha << d1.same(d2) << '\n';

    d1.setYear(2024);
    d1.setMonth(2);
    d1.setDay(29);
    d1.print();
    d2.setYear(2024);
    d2.setMonth(2);
    d2.setDay(29);
    cout << "Same after change? " << d1.same(d2) << '\n';

    try {
        Date invalid(31, 2, 2025);
    } catch (const exception& e) {
        cout << "Invalid date rejected: " << e.what() << '\n';
    }
    return 0;
}
