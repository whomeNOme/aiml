#include <iomanip>
#include <iostream>

class Shaped {
public:
    virtual ~Shaped() = default;
    virtual void display_area() const = 0;
    void display_area(const char* name, double area) const {
        std::cout << name << ": " << std::fixed << std::setprecision(2)
                  << area << '\n';
    }
};

class Triangle : public Shaped {
    double base, height;

public:
    Triangle(double b, double h) : base(b), height(h) {}
    void display_area() const override {
        Shaped::display_area("Triangle", base * height / 2);
    }
};

class Rectangle : public Shaped {
    double width, height;

public:
    Rectangle(double w, double h) : width(w), height(h) {}
    void display_area() const override {
        Shaped::display_area("Rectangle", width * height);
    }
};

class Circle : public Shaped {
    double radius;

public:
    explicit Circle(double r) : radius(r) {}
    void display_area() const override {
        Shaped::display_area("Circle", 3.141592653589793 * radius * radius);
    }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    Triangle triangle(6, 4);
    Rectangle rectangle(5, 3);
    Circle circle(2);
    const Shaped* shapes[] = {&triangle, &rectangle, &circle};
    for (const Shaped* shape : shapes) shape->display_area();
}
