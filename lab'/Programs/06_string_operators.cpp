#include <iostream>
#include <string>
#include <utility>

class LabString {
    std::string value;

public:
    explicit LabString(std::string text = "") : value(std::move(text)) {}
    LabString(const LabString&) = default;

    LabString operator+(const LabString& other) const {
        return LabString(value + other.value);
    }

    bool operator==(const LabString& other) const {
        return value == other.value;
    }
    char& operator[](std::size_t index) { return value.at(index); }
    const char& operator[](std::size_t index) const { return value.at(index); }

    LabString& operator=(const LabString& other) {
        value = other.value;
        return *this;
    }

    const std::string& text() const { return value; }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    LabString first("Object"), second(" Lab"), other;
    LabString combined = first + second;
    other = combined;
    std::cout << "Concatenation: " << combined.text() << '\n'
              << "First character: " << combined[0] << '\n'
              << std::boolalpha << "Copy matches: "
              << (other == combined) << '\n';
    other[0] = 'o';
    std::cout << "Edited copy: " << other.text() << '\n'
              << "Copy matches: " << (other == combined) << '\n';
}
