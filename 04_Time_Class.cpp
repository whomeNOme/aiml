#include <iostream>
#include <iomanip>
#include <stdexcept>
using namespace std;

class Time {
private:
    int hours, minutes, seconds;

public:
    Time() : hours(0), minutes(0), seconds(0) {}

    Time(int h, int m, int s) : hours(h), minutes(m), seconds(s) {
        if (h < 0 || m < 0 || m > 59 || s < 0 || s > 59)
            throw invalid_argument("Invalid time");
    }

    void display() const {
        cout << setfill('0') << setw(2) << hours << ':'
             << setw(2) << minutes << ':' << setw(2) << seconds
             << setfill(' ') << '\n';
    }

    Time add(const Time& a, const Time& b) const {
        int totalSeconds = a.hours * 3600 + a.minutes * 60 + a.seconds
                         + b.hours * 3600 + b.minutes * 60 + b.seconds;
        int h = totalSeconds / 3600;
        int m = (totalSeconds % 3600) / 60;
        int s = totalSeconds % 60;
        return Time(h, m, s);
    }
};

int main() {
    Time t1(11, 50, 45);
    Time t2(2, 15, 30);
    Time empty;

    cout << "First time: ";
    t1.display();
    cout << "Second time: ";
    t2.display();
    cout << "Default time: ";
    empty.display();

    Time sum = t1.add(t1, t2);
    cout << "Sum: ";
    sum.display();
    return 0;
}
