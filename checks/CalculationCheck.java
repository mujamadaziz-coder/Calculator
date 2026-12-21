import uz.homework.calculator.Calculation;

public class CalculationCheck {
    public static void main(String[] args) {
        check("2+3×4", "14");
        check("8÷2×3", "12");
        check("0.1+0.2", "0.3");
        check("-5+2", "-3");
        check("50%×200", "100");
        check("7-10", "-3");
        check("1÷4", "0.25");
        rejects("1÷0");
        rejects("2+");
        rejects("1..5");
        rejects("");
        System.out.println("11 calculator checks passed");
    }
    static void check(String input, String expected) {
        String actual = Calculation.evaluate(input);
        if (!expected.equals(actual)) throw new AssertionError(input + ": " + actual);
    }
    static void rejects(String input) {
        try { Calculation.evaluate(input); } catch (RuntimeException expected) { return; }
        throw new AssertionError("Accepted invalid input: " + input);
    }
}
