interface Playable {
    void play();
}

class Guitar implements Playable {
    @Override
    public void play() {
        System.out.println("Guitar plays a chord.");
    }
}

class Drum implements Playable {
    @Override
    public void play() {
        System.out.println("Drum plays a beat.");
    }
}

public class InterfaceDemo {
    public static void main(String[] args) {
        System.out.println("Name: Abbas Zaheer\nRoll No: 24BCD001");
        Playable[] instruments = {new Guitar(), new Drum()};
        for (Playable instrument : instruments) {
            instrument.play();
        }
    }
}
