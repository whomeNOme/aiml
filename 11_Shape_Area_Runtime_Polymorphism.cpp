#include <iostream>
using namespace std;

class Shape {
public:
    virtual void display_area() const {
        cout << "Area not defined\n";
    }
    virtual ~Shape() = default;
};

class Triangle : public Shape {
private:
    double base, height;

public:
    Triangle(double b, double h) : base(b), height(h) {}

    void display_area() const override {
        cout << "Triangle area: " << 0.5 * base * height << '\n';
    }
};

class Rectangle : public Shape {
private:
    double length, width;

public:
    Rectangle(double l, double w) : length(l), width(w) {}

    void display_area() const override {
        cout << "Rectangle area: " << length * width << '\n';
    }
};

class Circle : public Shape {
private:
    double radius;

public:
    Circle(double r) : radius(r) {}

    void display_area() const override {
        const double PI = 3.14159265358979323846;
        cout << "Circle area: " << PI * radius * radius << '\n';
    }
};

int main() {
    Shape* shapes[] = {
        new Triangle(10, 5),
        new Rectangle(8, 4),
        new Circle(3)
    };

    for (Shape* shape : shapes)
        shape->display_area();

    for (Shape* shape : shapes)
        delete shape;

    return 0;
}
