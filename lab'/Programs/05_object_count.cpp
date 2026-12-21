#include <iostream>

class Tracked {
    static inline int created = 0;
    static inline int destroyed = 0;

public:
    Tracked() { ++created; }
    Tracked(const Tracked&) { ++created; }
    ~Tracked() { ++destroyed; }

    static void report(const char* stage) {
        std::cout << stage << ": " << created << " created, "
                  << destroyed << " destroyed, " << created - destroyed
                  << " alive\n";
    }
};

int main() {
    std::cout << "Name: Abbas Zaheer\nRoll No: 24BCD001\n";
    {
        Tracked outer;
        Tracked::report("In outer block");
        {
            Tracked first, second;
            Tracked::report("In inner block");
        }
        Tracked::report("After inner block");
    }
    Tracked::report("After outer block");
}
