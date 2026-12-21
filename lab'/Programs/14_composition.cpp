#include <iostream>
#include <string>

class Address {
    std::string street, city, zipCode;

public:
    Address(const std::string& street, const std::string& city,
            const std::string& zipCode)
        : street(street), city(city), zipCode(zipCode) {}

    void display() const {
        std::cout << street << ", " << city << " " << zipCode << '\n';
    }
};

class Person {
    std::string name;
    int age;
    Address address;

public:
    Person(const std::string& name, int age, const Address& address)
        : name(name), age(age), address(address) {}

    void display() const {
        std::cout << "Name: " << name << "\nAge: " << age << "\nAddress: ";
        address.display();
    }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    Person first("Asha", 20, Address("12 Jamia Road", "New Delhi", "110025"));
    Person second("Kabir", 21, Address("8 Park Street", "Kolkata", "700016"));
    first.display();
    std::cout << '\n';
    second.display();
}
