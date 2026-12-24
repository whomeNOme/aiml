#include <iostream>
using namespace std;

class Shape {
public:
    virtual double area() const = 0;
    virtual ~Shape() = default;
};

class Circle : public Shape {
private:
    double radius;

public:
    Circle(double r) : radius(r) {}

    double area() const override {
        const double PI = 3.14159265358979323846;
        return PI * radius * radius;
    }
};

class Rectangle : public Shape {
private:
    double length, width;

public:
    Rectangle(double l, double w) : length(l), width(w) {}

    double area() const override {
        return length * width;
    }
};

class Triangle : public Shape {
private:
    double base, height;

public:
    Triangle(double b, double h) : base(b), height(h) {}

    double area() const override {
        return 0.5 * base * height;
    }
};

int main() {
    Circle circle(2);
    Rectangle rectangle(4, 5);
    Triangle triangle(3, 6);
    Shape* shapes[] = {&circle, &rectangle, &triangle};
    const char* names[] = {"Circle", "Rectangle", "Triangle"};

    for (int i = 0; i < 3; ++i)
        cout << names[i] << " area: " << shapes[i]->area() << '\n';

    return 0;
}
