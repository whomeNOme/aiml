#include <iomanip>
#include <iostream>

class Shape {
public:
    virtual ~Shape() = default;
    virtual double area() const = 0;
};

class Circle : public Shape {
    double radius;

public:
    explicit Circle(double r) : radius(r) {}
    double area() const override { return 3.141592653589793 * radius * radius; }
};

class Rectangle : public Shape {
    double width, height;

public:
    Rectangle(double w, double h) : width(w), height(h) {}
    double area() const override { return width * height; }
};

class Triangle : public Shape {
    double base, height;

public:
    Triangle(double b, double h) : base(b), height(h) {}
    double area() const override { return base * height / 2; }
};

void printArea(const char* name, const Shape& shape) {
    std::cout << name << ": " << shape.area() << '\n';
}

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    std::cout << std::fixed << std::setprecision(2);
    printArea("Circle", Circle(3));
    printArea("Rectangle", Rectangle(8, 2));
    printArea("Triangle", Triangle(5, 7));
}
