#!/usr/bin/env python3
"""calc_eval - Calculator with variables, functions, and operator precedence."""
import sys, math, re

class Calculator:
    def __init__(self):
        self.vars = {"pi": math.pi, "e": math.e}
        self.funcs = {
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "sqrt": math.sqrt, "abs": abs, "log": math.log,
            "log2": math.log2, "log10": math.log10,
            "floor": math.floor, "ceil": math.ceil,
            "min": min, "max": max, "pow": pow,
        }

    def tokenize(self, expr):
        tokens = []
        i = 0
        while i < len(expr):
            if expr[i].isspace():
                i += 1
            elif expr[i] in "+-*/()%^,=":
                tokens.append(expr[i])
                i += 1
            elif expr[i].isdigit() or expr[i] == ".":
                j = i
                while j < len(expr) and (expr[j].isdigit() or expr[j] == "."):
                    j += 1
                tokens.append(float(expr[i:j]))
                i = j
            elif expr[i].isalpha() or expr[i] == "_":
                j = i
                while j < len(expr) and (expr[j].isalnum() or expr[j] == "_"):
                    j += 1
                tokens.append(expr[i:j])
                i = j
            else:
                i += 1
        return tokens

    def parse_expr(self, tokens, pos):
        left, pos = self.parse_term(tokens, pos)
        while pos < len(tokens) and tokens[pos] in ("+", "-"):
            op = tokens[pos]
            pos += 1
            right, pos = self.parse_term(tokens, pos)
            left = left + right if op == "+" else left - right
        return left, pos

    def parse_term(self, tokens, pos):
        left, pos = self.parse_power(tokens, pos)
        while pos < len(tokens) and tokens[pos] in ("*", "/", "%"):
            op = tokens[pos]
            pos += 1
            right, pos = self.parse_power(tokens, pos)
            if op == "*": left *= right
            elif op == "/": left /= right
            else: left %= right
        return left, pos

    def parse_power(self, tokens, pos):
        base, pos = self.parse_unary(tokens, pos)
        if pos < len(tokens) and tokens[pos] == "^":
            pos += 1
            exp, pos = self.parse_power(tokens, pos)
            base = base ** exp
        return base, pos

    def parse_unary(self, tokens, pos):
        if pos < len(tokens) and tokens[pos] == "-":
            pos += 1
            val, pos = self.parse_atom(tokens, pos)
            return -val, pos
        return self.parse_atom(tokens, pos)

    def parse_atom(self, tokens, pos):
        t = tokens[pos]
        if isinstance(t, float):
            return t, pos + 1
        if isinstance(t, str) and t == "(":
            pos += 1
            val, pos = self.parse_expr(tokens, pos)
            pos += 1  # skip )
            return val, pos
        if isinstance(t, str) and t in self.funcs:
            fname = t
            pos += 2  # skip name and (
            args = []
            val, pos = self.parse_expr(tokens, pos)
            args.append(val)
            while pos < len(tokens) and tokens[pos] == ",":
                pos += 1
                val, pos = self.parse_expr(tokens, pos)
                args.append(val)
            pos += 1  # skip )
            return self.funcs[fname](*args), pos
        if isinstance(t, str) and t in self.vars:
            return self.vars[t], pos + 1
        raise ValueError(f"Unexpected: {t}")

    def eval(self, expr):
        tokens = self.tokenize(expr)
        if len(tokens) >= 3 and isinstance(tokens[0], str) and tokens[1] == "=":
            name = tokens[0]
            val, _ = self.parse_expr(tokens, 2)
            self.vars[name] = val
            return val
        val, _ = self.parse_expr(tokens, 0)
        return val

def test():
    c = Calculator()
    assert c.eval("2 + 3") == 5
    assert c.eval("2 + 3 * 4") == 14
    assert c.eval("(2 + 3) * 4") == 20
    assert abs(c.eval("sqrt(16)") - 4) < 0.01
    assert abs(c.eval("sin(0)")) < 0.01
    assert abs(c.eval("pi") - 3.14159) < 0.001
    assert c.eval("2 ^ 10") == 1024
    c.eval("x = 5")
    assert c.eval("x * 2") == 10
    assert c.eval("10 % 3") == 1
    assert abs(c.eval("max(3, 7)") - 7) < 0.01
    assert abs(c.eval("pow(2, 8)") - 256) < 0.01
    assert c.eval("-5 + 3") == -2
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("calc_eval: Calculator. Use --test")
