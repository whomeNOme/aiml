#include <array>
#include <iostream>
#include <string>
#include <utility>

void normalize(std::string& text) {
    std::size_t length = 0;
    for (char c : text) {
        if (c >= 'a' && c <= 'z') c = 'A' + (c - 'a');
        if (c >= 'A' && c <= 'Z') text[length++] = c == 'J' ? 'I' : c;
    }
    text.resize(length);
}

class Playfair {
    std::array<char, 25> square{};
    std::array<int, 26> position{};

public:
    explicit Playfair(const std::string& key) {
        position.fill(-1);
        int next = 0;
        auto insert = [&](char c) {
            if (position[c - 'A'] != -1) return;
            position[c - 'A'] = next;
            square[next++] = c;
        };
        for (char c : key) insert(c);
        for (char c = 'A'; c <= 'Z'; ++c) {
            if (c != 'J') insert(c);
        }
    }

    void print_square() const {
        std::cout << "Key matrix (I/J combined):\n";
        for (std::size_t i = 0; i < square.size(); ++i) {
            std::cout << square[i] << (i % 5 == 4 ? '\n' : ' ');
        }
    }

    void transform(std::string& text, int step) const {
        for (std::size_t i = 0; i < text.size(); i += 2) {
            int first = position[text[i] - 'A'];
            int second = position[text[i + 1] - 'A'];
            int row1 = first / 5, col1 = first % 5;
            int row2 = second / 5, col2 = second % 5;
            if (row1 == row2) {
                col1 = (col1 + step) % 5;
                col2 = (col2 + step) % 5;
            } else if (col1 == col2) {
                row1 = (row1 + step) % 5;
                row2 = (row2 + step) % 5;
            } else {
                std::swap(col1, col2);
            }
            text[i] = square[row1 * 5 + col1];
            text[i + 1] = square[row2 * 5 + col2];
        }
    }
};

std::string prepare(const std::string& text) {
    std::string prepared;
    prepared.reserve(text.size());
    std::size_t i = 0;
    while (i < text.size()) {
        char first = text[i++];
        prepared += first;
        if (i < text.size() && text[i] != first) {
            prepared += text[i++];
        } else {
            prepared += first == 'X' ? 'Q' : 'X';
        }
    }
    return prepared;
}

int main() {
    std::string key, text;
    std::cout << "Enter key:\n";
    std::getline(std::cin, key);
    normalize(key);
    if (key.empty()) {
        std::cerr << "Invalid key: expected at least one letter.\n";
        return 1;
    }

    std::cout << "Enter plaintext:\n";
    if (!std::getline(std::cin, text)) {
        std::cerr << "Missing plaintext.\n";
        return 1;
    }
    normalize(text);
    if (text.empty()) {
        std::cerr << "Invalid plaintext: expected at least one letter.\n";
        return 1;
    }

    Playfair cipher(key);
    cipher.print_square();
    std::string prepared = prepare(text);
    std::cout << "Prepared text: " << prepared << '\n';
    cipher.transform(prepared, 1);
    std::cout << "Cipher text: " << prepared << '\n';
    cipher.transform(prepared, 4);
    std::cout << "Decrypted text: " << prepared << '\n';
}
