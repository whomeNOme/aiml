#include <iostream>

class Vehicle {
public:
    virtual ~Vehicle() = default;
    virtual void start() const = 0;
    virtual void stop() const = 0;
};

class Car : public Vehicle {
public:
    void start() const override { std::cout << "Car started.\n"; }
    void stop() const override { std::cout << "Car stopped.\n"; }
};

class Bike : public Vehicle {
public:
    void start() const override { std::cout << "Bike started.\n"; }
    void stop() const override { std::cout << "Bike stopped.\n"; }
};

class Bus : public Vehicle {
public:
    void start() const override { std::cout << "Bus started.\n"; }
    void stop() const override { std::cout << "Bus stopped.\n"; }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    Car car;
    Bike bike;
    Bus bus;
    const Vehicle* vehicles[] = {&car, &bike, &bus};
    for (const Vehicle* vehicle : vehicles) {
        vehicle->start();
        vehicle->stop();
    }
}
