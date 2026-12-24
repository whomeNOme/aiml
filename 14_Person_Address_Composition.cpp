#include <iostream>
#include <string>
using namespace std;

class Address {
private:
    string street, city, zipCode;

public:
    Address(const string& s = "", const string& c = "", const string& z = "")
        : street(s), city(c), zipCode(z) {}

    void display() const {
        cout << street << ", " << city << " - " << zipCode << '\n';
    }
};

class Person {
private:
    string name;
    int age;
    Address address;

public:
    Person(const string& n, int a, const Address& addr)
        : name(n), age(a), address(addr) {}

    void setAddress(const Address& addr) {
        address = addr;
    }

    void display() const {
        cout << "Name: " << name << '\n';
        cout << "Age: " << age << '\n';
        cout << "Address: ";
        address.display();
    }
};

int main() {
    Address home("12 Main Road", "Lahore", "54000");
    Person person("Ali", 20, home);
    cout << "Initial details:\n";
    person.display();

    Address NewHome("45 Garden Street", "Karachi", "75500");
    person.setAddress(NewHome);
    cout << "\nUpdated details:\n";
    person.display();

    return 0;
}
