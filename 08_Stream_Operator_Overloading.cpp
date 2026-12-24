#include <iostream>
using namespace std;

class Complex {
private:
    double real, imaginary;

public:
    Complex(double r = 0, double i = 0) : real(r), imaginary(i) {}

    friend istream& operator>>(istream& in, Complex& c) {
        in >> c.real >> c.imaginary;
        return in;
    }

    friend ostream& operator<<(ostream& out, const Complex& c) {
        out << c.real;
        if (c.imaginary >= 0)
            out << " + " << c.imaginary << 'i';
        else
            out << " - " << -c.imaginary << 'i';
        return out;
    }
};

int main() {
    Complex number;
    cout << "Enter real and imaginary part: ";
    cin >> number;
    cout << "Complex number: " << number << '\n';
    return 0;
}
