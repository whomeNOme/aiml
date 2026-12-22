#include <iostream>
#include <string>
#include <string_view>

bool is_binary(const std::string& bits) {
    return !bits.empty() && bits.find_first_not_of("01") == std::string::npos;
}

void mod2_divide(std::string& bits, const std::string& generator) {
    std::size_t last = bits.size() - generator.size();
    for (std::size_t i = 0; i <= last; ++i) {
        if (bits[i] != '1') continue;
        for (std::size_t j = 0; j < generator.size(); ++j) {
            bits[i + j] = bits[i + j] == generator[j] ? '0' : '1';
        }
    }
}

int main() {
    std::string data, generator;
    std::cout << "[Sender]\nEnter data bits:\n";
    if (!(std::cin >> data) || !is_binary(data)) {
        std::cerr << "Invalid data: expected binary digits.\n";
        return 1;
    }
    std::cout << "Enter generator polynomial bits:\n";
    if (!(std::cin >> generator) || generator.size() < 2 || !is_binary(generator)
        || generator.front() != '1' || generator.back() != '1') {
        std::cerr << "Invalid generator: expected at least two binary digits, starting and ending with 1.\n";
        return 1;
    }

    std::size_t degree = generator.size() - 1;
    std::string bits = data;
    bits.append(degree, '0');
    std::cout << "Padded data: " << bits << '\n';
    mod2_divide(bits, generator);
    auto remainder = std::string_view(bits).substr(data.size());
    std::cout << "CRC (remainder): " << remainder << '\n';
    std::cout << "Transmitted codeword: " << data << remainder << '\n';

    std::cout << "\n[Receiver]\n";
    char again;
    do {
        std::cout << "Enter received codeword:\n";
        if (!(std::cin >> bits)) break;
        if (bits.size() < generator.size() || !is_binary(bits)) {
            std::cerr << "Invalid codeword: expected binary digits at least as long as the generator.\n";
        } else {
            mod2_divide(bits, generator);
            auto received_remainder = std::string_view(bits).substr(bits.size() - degree);
            std::cout << "Remainder: " << received_remainder << '\n';
            if (received_remainder.find('1') == std::string_view::npos) {
                std::cout << "No error detected\n";
            } else {
                std::cout << "Error detected\n";
            }
        }
        std::cout << "Check another codeword? (y/n):\n";
    } while (std::cin >> again && (again == 'y' || again == 'Y'));
}
