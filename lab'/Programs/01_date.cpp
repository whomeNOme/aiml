#include <iomanip>
#include <iostream>
#include <stdexcept>

class Date {
    int day, month, year;

    static void validate(int d, int m, int y) {
        if (y < 1 || m < 1 || m > 12)
            throw std::invalid_argument("Invalid month or year");
        const int days[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
        const bool leap = y % 4 == 0 && (y % 100 != 0 || y % 400 == 0);
        if (d < 1 || d > days[m - 1] + (m == 2 && leap))
            throw std::invalid_argument("Invalid day");
    }

public:
    Date(int d, int m, int y) : day(d), month(m), year(y) { validate(d, m, y); }
    void setDay(int d) { validate(d, month, year); day = d; }
    void setMonth(int m) { validate(day, m, year); month = m; }
    void setYear(int y) { validate(day, month, y); year = y; }

    void print() const {
        const char* names[] = {"January", "February", "March", "April", "May",
                               "June", "July", "August", "September", "October",
                               "November", "December"};
        std::cout << names[month - 1] << ' ' << std::setw(2)
                  << std::setfill('0')
                  << day << ", " << std::setw(4) << year
                  << std::setfill(' ') << '\n';
    }

    bool equals(const Date& other) const {
        return day == other.day && month == other.month && year == other.year;
    }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    Date first(29, 2, 2024), second(6, 8, 2026);
    first.print();
    try { first.setYear(2025); }
    catch (const std::invalid_argument& error) {
        std::cout << error.what() << '\n';
    }
    first.setDay(6);
    first.setMonth(8);
    first.setYear(2026);
    first.print();
    std::cout << std::boolalpha << "Dates match: "
              << first.equals(second) << '\n';
}
