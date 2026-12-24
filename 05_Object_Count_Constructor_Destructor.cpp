#include <iostream>
#include <string>
using namespace std;

class Counter {
private:
    static int created;
    static int destroyed;
    string name;

public:
    Counter(string n) : name(n) {
        ++created;
        cout << "Created " << name << '\n';
    }

    ~Counter() {
        ++destroyed;
        cout << "Destroyed " << name << '\n';
    }

    static int alive() { return created - destroyed; }
    static int totalCreated() { return created; }
    static int totalDestroyed() { return destroyed; }
};

int Counter::created = 0;
int Counter::destroyed = 0;

int main() {
    cout << "Objects created: " << Counter::totalCreated()
         << ", alive: " << Counter::alive() << "\n\n";

    {
        Counter a("a");
        {
            Counter b("b");
            Counter c("c");
            cout << "Inside inner block alive: " << Counter::alive() << '\n';
        }
        cout << "After inner block alive: " << Counter::alive() << '\n';
    }

    cout << "\nFinal created: " << Counter::totalCreated()
         << ", destroyed: " << Counter::totalDestroyed()
         << ", alive: " << Counter::alive() << '\n';
    return 0;
}
