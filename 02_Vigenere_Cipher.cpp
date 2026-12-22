#include <algorithm>
#include <iostream>
#include <string>

char letter_base(char c) {
    if (c >= 'A' && c <= 'Z') return 'A';
    if (c >= 'a' && c <= 'z') return 'a';
    return '\0';
}

void vigenere(std::string& text, const std::string& key, bool encrypt) {
    std::size_t index = 0;
    for (char& c : text) {
        char base = letter_base(c);
        if (!base) continue;
        char letter = key[index];
        int shift = letter - letter_base(letter);
        if (!encrypt) shift = 26 - shift;
        c = base + (c - base + shift) % 26;
        if (++index == key.size()) index = 0;
    }
}

int main() {
    std::string text, key;
    std::cout << "Enter plaintext:\n";
    if (!std::getline(std::cin, text)) {
        std::cerr << "Missing plaintext.\n";
        return 1;
    }

    std::cout << "Enter keyword:\n";
    if (!(std::cin >> key)
        || !std::all_of(key.begin(), key.end(), [](char c) { return letter_base(c) != '\0'; })) {
        std::cerr << "Invalid keyword: expected one or more letters.\n";
        return 1;
    }

    vigenere(text, key, true);
    std::cout << "Cipher text: " << text << '\n';
    vigenere(text, key, false);
    std::cout << "Decrypted text: " << text << '\n';
}
