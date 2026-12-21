#include <iostream>

inline long long add(int a, int b) { return 1LL * a + b; }
inline long long subtract(int a, int b) { return 1LL * a - b; }
inline long long multiply(int a, int b) { return 1LL * a * b; }
inline double divide(int a, int b) { return static_cast<double>(a) / b; }
inline long long modulus(int a, int b) { return static_cast<long long>(a) % b; }

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    int a, b;
    std::cout << "Enter two integers: ";
    if (!(std::cin >> a >> b)) return 1;
    std::cout << "Sum: " << add(a, b) << '\n'
              << "Difference: " << subtract(a, b) << '\n'
              << "Product: " << multiply(a, b) << '\n';
    if (b != 0) {
        std::cout << "Quotient: " << divide(a, b) << '\n'
                  << "Remainder: " << modulus(a, b) << '\n';
    } else {
        std::cout << "Division and modulus require a nonzero divisor.\n";
    }
}
