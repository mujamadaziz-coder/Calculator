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
        check("2+3", "5");
        check("9-4", "5");
        check("2-5", "-3");
        check("8×-2", "-16");
        input(new String[]{"2", "+", "3"}, "5");
        input(new String[]{"9", "−", "4"}, "5");
        input(new String[]{"8", "×", "−", "2"}, "-16");
        input(new String[]{".", "5", "+", ".", "2"}, "0.7");
        rejects("1÷0");
        rejects("2+");
        rejects("1..5");
        rejects("");
        System.out.println("19 calculator checks passed");
    }
    static void check(String input, String expected) {
        String actual = Calculation.evaluate(input);
        if (!expected.equals(actual)) throw new AssertionError(input + ": " + actual);
    }
    static void rejects(String input) {
        try { Calculation.evaluate(input); } catch (RuntimeException expected) { return; }
        throw new AssertionError("Accepted invalid input: " + input);
    }
    static void input(String[] keys, String expected) {
        String expression = "";
        for (String key : keys) expression = Calculation.append(expression, key);
        check(expression, expected);
    }
}
