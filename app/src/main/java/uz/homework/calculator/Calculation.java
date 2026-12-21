package uz.homework.calculator;

import java.math.BigDecimal;
import java.math.MathContext;

/** Four-operation calculator; multiplication and division have priority. */
public final class Calculation {
    private final String text;
    private int pos;
    private Calculation(String text) { this.text = text; }
    public static String evaluate(String text) {
        Calculation p = new Calculation(text);
        BigDecimal value = p.expression();
        if (p.pos != text.length()) throw new IllegalArgumentException();
        return value.stripTrailingZeros().toPlainString();
    }
    public static String append(String expression, String key) {
        key = key.replace('−', '-').replace('*', '×').replace('/', '÷').replace(',', '.');
        if (expression.length() >= 100) return expression;
        if (key.matches("[0-9]+")) return expression + (expression.endsWith("%") ? "×" : "") + key;
        if (key.equals(".")) {
            String tail = expression.substring(Math.max(Math.max(expression.lastIndexOf('+'), expression.lastIndexOf('-')), Math.max(expression.lastIndexOf('×'), expression.lastIndexOf('÷'))) + 1);
            if (tail.contains(".") || tail.contains("%")) return expression;
            return expression + (tail.isEmpty() ? "0." : ".");
        }
        if (key.equals("%")) return !expression.isEmpty() && Character.isDigit(expression.charAt(expression.length()-1)) ? expression + key : expression;
        if (key.length() == 1 && "+-×÷".contains(key)) {
            if (expression.isEmpty()) return key.equals("-") ? "-" : "";
            char last = expression.charAt(expression.length()-1);
            if ("+-×÷".indexOf(last) >= 0) {
                if (key.equals("-") && (last == '×' || last == '÷')) return expression + key;
                expression = expression.replaceAll("[+×÷-]+$", "");
                if (expression.isEmpty()) return key.equals("-") ? "-" : "";
            }
            return expression + key;
        }
        return expression;
    }
    private boolean eat(char c) {
        if (pos < text.length() && text.charAt(pos) == c) { pos++; return true; }
        return false;
    }
    private BigDecimal expression() {
        BigDecimal v = term();
        while (pos < text.length()) {
            if (eat('+')) v = v.add(term());
            else if (eat('-')) v = v.subtract(term());
            else break;
        }
        return v;
    }
    private BigDecimal term() {
        BigDecimal v = number();
        while (pos < text.length()) {
            if (eat('×')) v = v.multiply(number(), MathContext.DECIMAL64);
            else if (eat('÷')) v = v.divide(number(), MathContext.DECIMAL64);
            else break;
        }
        return v;
    }
    private BigDecimal number() {
        boolean negative = eat('-');
        int start = pos;
        while (pos < text.length() && (Character.isDigit(text.charAt(pos)) || text.charAt(pos) == '.')) pos++;
        BigDecimal v = new BigDecimal(text.substring(start, pos));
        if (eat('%')) v = v.movePointLeft(2);
        return negative ? v.negate() : v;
    }
}
