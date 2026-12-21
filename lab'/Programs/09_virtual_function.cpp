#include <iostream>

class Message {
public:
    virtual ~Message() = default;
    virtual void show() const { std::cout << "Base message\n"; }
};

class Greeting : public Message {
public:
    void show() const override { std::cout << "Derived greeting\n"; }
};

void printMessage(const Message& message) { message.show(); }

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    Message base;
    Greeting derived;
    printMessage(base);
    printMessage(derived);
}
