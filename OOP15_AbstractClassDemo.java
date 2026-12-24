abstract class AbstractShape {
    abstract double area();
    abstract String name();
}

class AbstractCircle extends AbstractShape {
    private double radius;

    AbstractCircle(double radius) {
        this.radius = radius;
    }

    @Override
    double area() {
        return Math.PI * radius * radius;
    }

    @Override
    String name() {
        return "Circle";
    }
}

class AbstractRectangle extends AbstractShape {
    private double length, width;

    AbstractRectangle(double length, double width) {
        this.length = length;
        this.width = width;
    }

    @Override
    double area() {
        return length * width;
    }

    @Override
    String name() {
        return "Rectangle";
    }
}

public class OOP15_AbstractClassDemo {
    public static void main(String[] args) {
        AbstractShape[] shapes = {new AbstractCircle(3), new AbstractRectangle(4, 5)};

        for (AbstractShape shape : shapes) {
            System.out.printf("%s area: %.2f%n", shape.name(), shape.area());
        }
    }
}
