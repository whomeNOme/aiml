#include <iostream>

class Person {
    int id;

public:
    explicit Person(int value) : id(value) {}
    int getId() const { return id; }
};

class Student : virtual public Person {
public:
    explicit Student(int id) : Person(id) {}
};

class Employee : virtual public Person {
public:
    explicit Employee(int id) : Person(id) {}
};

class TeachingAssistant : public Student, public Employee {
public:
    explicit TeachingAssistant(int id)
        : Person(id), Student(id), Employee(id) {}
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    TeachingAssistant assistant(101);
    const Person* fromStudent = static_cast<const Student*>(&assistant);
    const Person* fromEmployee = static_cast<const Employee*>(&assistant);
    std::cout << "ID through Student: " << fromStudent->getId() << '\n'
              << "ID through Employee: " << fromEmployee->getId() << '\n'
              << std::boolalpha << "One shared Person: "
              << (fromStudent == fromEmployee) << '\n';
}
