interface ShapeInterface {
    double area();
    String name();
}

class InterfaceCircle implements ShapeInterface {
    private double radius;

    InterfaceCircle(double radius) {
        this.radius = radius;
    }

    public double area() {
        return Math.PI * radius * radius;
    }

    public String name() {
        return "Circle";
    }
}

class InterfaceRectangle implements ShapeInterface {
    private double length, width;

    InterfaceRectangle(double length, double width) {
        this.length = length;
        this.width = width;
    }

    public double area() {
        return length * width;
    }

    public String name() {
        return "Rectangle";
    }
}

public class OOP16_InterfaceDemo {
    public static void main(String[] args) {
        ShapeInterface[] shapes = {new InterfaceCircle(3), new InterfaceRectangle(4, 5)};

        for (ShapeInterface shape : shapes) {
            System.out.printf("%s area: %.2f%n", shape.name(), shape.area());
        }
    }
}
