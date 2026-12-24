#include <iostream>
using namespace std;

class Animal {
public:
    virtual void speak() const {
        cout << "Animal makes a sound\n";
    }
    virtual ~Animal() = default;
};

class Dog : public Animal {
public:
    void speak() const override {
        cout << "Dog barks\n";
    }
};

class Cat : public Animal {
public:
    void speak() const override {
        cout << "Cat meows\n";
    }
};

int main() {
    Dog dog;
    Cat cat;
    Animal* animals[] = {&dog, &cat};

    for (Animal* animal : animals)
        animal->speak();

    return 0;
}
