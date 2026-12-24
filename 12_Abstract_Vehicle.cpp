#include <iostream>
using namespace std;

class Vehicle {
public:
    virtual void start() const = 0;
    virtual void stop() const = 0;
    virtual ~Vehicle() = default;
};

class Car : public Vehicle {
public:
    void start() const override { cout << "Car started\n"; }
    void stop() const override { cout << "Car stopped\n"; }
};

class Bike : public Vehicle {
public:
    void start() const override { cout << "Bike started\n"; }
    void stop() const override { cout << "Bike stopped\n"; }
};

class Bus : public Vehicle {
public:
    void start() const override { cout << "Bus started\n"; }
    void stop() const override { cout << "Bus stopped\n"; }
};

int main() {
    Car car;
    Bike bike;
    Bus bus;
    Vehicle* vehicles[] = {&car, &bike, &bus};

    for (Vehicle* vehicle : vehicles) {
        vehicle->start();
        vehicle->stop();
    }
    return 0;
}
