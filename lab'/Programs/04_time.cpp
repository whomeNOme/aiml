#include <iomanip>
#include <iostream>
#include <stdexcept>

class TIME {
    int hours, minutes, seconds;

    int totalSeconds() const { return hours * 3600 + minutes * 60 + seconds; }

public:
    TIME(int h = 0, int m = 0, int s = 0) : hours(h), minutes(m), seconds(s) {
        if (h < 0 || h > 23 || m < 0 || m > 59 || s < 0 || s > 59)
            throw std::invalid_argument("Invalid time");
    }

    void display() const {
        std::cout << std::setfill('0') << std::setw(2) << hours << ':'
                  << std::setw(2) << minutes << ':' << std::setw(2) << seconds
                  << std::setfill(' ') << '\n';
    }

    void add(const TIME& first, const TIME& second) {
        int total = (first.totalSeconds() + second.totalSeconds()) % 86400;
        hours = total / 3600;
        minutes = total / 60 % 60;
        seconds = total % 60;
    }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    TIME first(11, 50, 45), second(2, 19, 30), sum;
    std::cout << "First: "; first.display();
    std::cout << "Second: "; second.display();
    std::cout << "Default: "; sum.display();
    sum.add(first, second);
    std::cout << "Sum: "; sum.display();
}
