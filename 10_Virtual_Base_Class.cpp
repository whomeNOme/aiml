#include <iostream>
#include <string>
using namespace std;

class Person {
protected:
    string name;

public:
    Person(const string& n = "") : name(n) {}
    virtual ~Person() = default;
};

class Student : virtual public Person {
protected:
    string course;

public:
    Student(const string& n, const string& c = "") : Person(n), course(c) {}
};

class Teacher : virtual public Person {
protected:
    string subject;

public:
    Teacher(const string& n, const string& s = "") : Person(n), subject(s) {}
};

class TeachingAssistant : public Student, public Teacher {
public:
    TeachingAssistant(const string& n, const string& c, const string& s)
        : Person(n), Student(n, c), Teacher(n, s) {}

    void show() const {
        cout << "Name: " << name << '\n';
        cout << "Course: " << course << '\n';
        cout << "Subject: " << subject << '\n';
    }
};

int main() {
    TeachingAssistant assistant("Ali", "Data Structures", "OOP");
    assistant.show();
    return 0;
}
