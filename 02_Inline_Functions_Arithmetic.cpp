#include <iostream>
#include <stdexcept>
using namespace std;

inline int add(int a, int b) { return a + b; }
inline int subtract(int a, int b) { return a - b; }
inline int multiply(int a, int b) { return a * b; }

inline double divide(int a, int b) {
    if (b == 0) throw invalid_argument("Division by zero");
    return static_cast<double>(a) / b;
}

inline int modulo(int a, int b) {
    if (b == 0) throw invalid_argument("Modulo by zero");
    return a % b;
}

int main() {
    int a = 17, b = 5;

    cout << "Addition: " << add(a, b) << '\n';
    cout << "Subtraction: " << subtract(a, b) << '\n';
    cout << "Multiplication: " << multiply(a, b) << '\n';
    cout << "Division: " << divide(a, b) << '\n';
    cout << "Modulo: " << modulo(a, b) << '\n';

    try {
        cout << divide(10, 0) << '\n';
    } catch (const exception& e) {
        cout << "Division error: " << e.what() << '\n';
    }
    return 0;
}
