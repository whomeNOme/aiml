#include <iostream>
#include <vector>
#include <stdexcept>
#include <string>
using namespace std;

class Matrix {
private:
    int rows = 0, cols = 0;
    vector<vector<int>> data;

public:
    Matrix() = default;

    Matrix(int r, int c) : rows(r), cols(c), data(r, vector<int>(c, 0)) {}

    int getRows() const { return rows; }
    int getCols() const { return cols; }

    void read(const string& name) {
        cout << "Rows and columns for " << name << ": ";
        cin >> rows >> cols;
        if (rows <= 0 || cols <= 0)
            throw invalid_argument("Matrix dimensions must be positive");
        data.assign(rows, vector<int>(cols, 0));
        cout << "Enter the values:\n";
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < cols; ++j)
                cin >> data[i][j];
    }

    void display() const {
        for (int i = 0; i < rows; ++i) {
            for (int j = 0; j < cols; ++j) {
                if (j) cout << ' ';
                cout << data[i][j];
            }
            cout << '\n';
        }
    }

    Matrix operator+(const Matrix& other) const {
        if (rows != other.rows || cols != other.cols)
            throw invalid_argument("Addition needs matrices of the same size");
        Matrix result(rows, cols);
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < cols; ++j)
                result.data[i][j] = data[i][j] + other.data[i][j];
        return result;
    }

    Matrix operator-(const Matrix& other) const {
        if (rows != other.rows || cols != other.cols)
            throw invalid_argument("Subtraction needs matrices of the same size");
        Matrix result(rows, cols);
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < cols; ++j)
                result.data[i][j] = data[i][j] - other.data[i][j];
        return result;
    }

    Matrix operator*(const Matrix& other) const {
        if (cols != other.rows)
            throw invalid_argument("Multiplication needs A cols = B rows");
        Matrix result(rows, other.cols);
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < other.cols; ++j)
                for (int k = 0; k < cols; ++k)
                    result.data[i][j] += data[i][k] * other.data[k][j];
        return result;
    }
};

int main() {
    int choice;
    do {
        cout << "\n1. Add\n2. Subtract\n3. Multiply\n4. Exit\nChoice: ";
        if (!(cin >> choice)) break;

        try {
            if (choice == 1 || choice == 2 || choice == 3) {
                Matrix a, b;
                a.read("matrix A");
                b.read("matrix B");
                Matrix result = (choice == 1) ? (a + b)
                              : (choice == 2) ? (a - b)
                              : (a * b);
                cout << "Result:\n";
                result.display();
            } else if (choice != 4) {
                cout << "Invalid choice\n";
            }
        } catch (const exception& e) {
            cout << "Error: " << e.what() << '\n';
        }
    } while (choice != 4);
    return 0;
}
