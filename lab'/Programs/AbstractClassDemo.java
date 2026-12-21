abstract class Animal {
    abstract void speak();
}

class Dog extends Animal {
    @Override
    void speak() {
        System.out.println("Dog barks.");
    }
}

class Cat extends Animal {
    @Override
    void speak() {
        System.out.println("Cat meows.");
    }
}

public class AbstractClassDemo {
    public static void main(String[] args) {
        System.out.println("Name: Abbas Zaheer\nRoll No: 24BCD001");
        Animal[] animals = {new Dog(), new Cat()};
        for (Animal animal : animals) {
            animal.speak();
        }
    }
}
