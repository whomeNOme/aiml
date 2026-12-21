#include <iostream>
#include <string>

class Student {
    std::string name;
    int rollNumber = 0;

public:
    friend std::istream& operator>>(std::istream& input, Student& student) {
        std::string name;
        int rollNumber;
        if (std::getline(input >> std::ws, name) && input >> rollNumber) {
            student.name = name;
            student.rollNumber = rollNumber;
        }
        return input;
    }

    friend std::ostream& operator<<(std::ostream& output,
                                    const Student& student) {
        return output << "Name: " << student.name << '\n'
                      << "Roll number: " << student.rollNumber;
    }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    Student student;
    std::cout << "Enter name and roll number on separate lines:\n";
    if (!(std::cin >> student)) return 1;
    std::cout << student << '\n';
}
