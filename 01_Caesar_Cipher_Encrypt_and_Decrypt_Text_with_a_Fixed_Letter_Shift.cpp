#include <iostream>
#include <sstream>
#include <string>

void caesar(std::string& text, int shift) {
    for (char& c : text) {
        if (c >= 'A' && c <= 'Z') {
            c = 'A' + (c - 'A' + shift) % 26;
        } else if (c >= 'a' && c <= 'z') {
            c = 'a' + (c - 'a' + shift) % 26;
        }
    }
}

int main() {
    std::string text, key;
    std::cout << "Enter plaintext:\n";
    if (!std::getline(std::cin, text)) {
        std::cerr << "Missing plaintext.\n";
        return 1;
    }

    std::cout << "Enter shift key:\n";
    std::cin >> key;
    std::istringstream input(key);
    int shift;
    if (!(input >> shift) || input.peek() != std::char_traits<char>::eof()) {
        std::cerr << "Invalid shift key: expected an integer.\n";
        return 1;
    }

    shift = (shift % 26 + 26) % 26;
    caesar(text, shift);
    std::cout << "Cipher text: " << text << '\n';
    caesar(text, (26 - shift) % 26);
    std::cout << "Decrypted text: " << text << '\n';
}
