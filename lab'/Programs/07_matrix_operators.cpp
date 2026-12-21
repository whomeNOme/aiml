#include <iostream>
#include <stdexcept>
#include <vector>

class Matrix {
    int rows, cols;
    std::vector<std::vector<long long>> values;

    Matrix combine(const Matrix& other, int sign) const {
        if (rows != other.rows || cols != other.cols)
            throw std::invalid_argument(
                "Addition and subtraction need equal dimensions.");
        Matrix result(rows, cols);
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < cols; ++j)
                result.values[i][j] = values[i][j] + sign * other.values[i][j];
        return result;
    }

public:
    Matrix(int r, int c)
        : rows(r), cols(c), values(r, std::vector<long long>(c)) {}

    Matrix operator+(const Matrix& other) const { return combine(other, 1); }
    Matrix operator-(const Matrix& other) const { return combine(other, -1); }

    Matrix operator*(const Matrix& other) const {
        if (cols != other.rows)
            throw std::invalid_argument(
                "First columns must equal second rows.");
        Matrix result(rows, other.cols);
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < other.cols; ++j)
                for (int k = 0; k < cols; ++k)
                    result.values[i][j] += values[i][k] * other.values[k][j];
        return result;
    }

    static Matrix read(const char* label) {
        int r, c;
        std::cout << label << " rows and columns (1 to 100): ";
        if (!(std::cin >> r >> c) || r < 1 || r > 100 || c < 1 || c > 100)
            throw std::invalid_argument("Invalid dimensions.");
        Matrix result(r, c);
        std::cout << label << " entries (-1000000 to 1000000):\n";
        for (auto& row : result.values)
            for (auto& value : row)
                if (!(std::cin >> value) || value < -1000000 || value > 1000000)
                    throw std::invalid_argument("Invalid entry.");
        return result;
    }

    void print() const {
        for (const auto& row : values) {
            for (int j = 0; j < cols; ++j)
                std::cout << (j == 0 ? "" : " ") << row[j];
            std::cout << '\n';
        }
    }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    try {
        const Matrix a = Matrix::read("A");
        const Matrix b = Matrix::read("B");
        std::cout << "1 Add   2 Subtract   3 Multiply   0 Exit\n";
        int choice;
        while (std::cout << "Choice: " && std::cin >> choice && choice != 0) {
            try {
                switch (choice) {
                case 1: (a + b).print(); break;
                case 2: (a - b).print(); break;
                case 3: (a * b).print(); break;
                default: std::cout << "Invalid choice.\n";
                }
            } catch (const std::invalid_argument& error) {
                std::cout << error.what() << '\n';
            }
        }
        return std::cin ? 0 : 1;
    } catch (const std::invalid_argument& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
