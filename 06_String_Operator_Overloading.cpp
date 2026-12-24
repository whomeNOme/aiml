#include <iostream>
#include <string>
#include <stdexcept>
using namespace std;

class MyString {
private:
    string text;

public:
    MyString(const string& s = "") : text(s) {}

    MyString operator+(const MyString& other) const {
        return MyString(text + other.text);
    }

    bool operator==(const MyString& other) const {
        return text == other.text;
    }

    char& operator[](int index) {
        return text.at(index);
    }

    char operator[](int index) const {
        return text.at(index);
    }

    MyString& operator=(const MyString& other) {
        if (this != &other) text = other.text;
        return *this;
    }

    const string& get() const { return text; }
};

int main() {
    MyString first("Hello");
    MyString second(" World");
    MyString result = first + second;
    MyString copy;

    cout << "Concatenated: " << result.get() << '\n';
    cout << "Equal strings? " << boolalpha << (first == MyString("Hello")) << '\n';

    result[0] = 'h';
    cout << "After result[0] = 'h': " << result.get() << '\n';

    copy = result;
    cout << "Copied string: " << copy.get() << '\n';
    cout << "Copy equals original? " << (copy == result) << '\n';
    return 0;
}
