"""Semantic analysis: declarations and data types."""

NUMBERS = ("int", "float")


class SemanticAnalyzer:
    def __init__(self):
        self.symbols = {}  # variable name -> type (one global scope)
        self.errors = []

    def error(self, token, message):
        self.errors.append(f"Line {token[2]}, column {token[3]}: {message}")

    def lookup(self, token):
        name = token[1]
        if name not in self.symbols:
            self.error(token, f"variable '{name}' is not declared")
            return None
        return self.symbols[name]

    def check_assign(self, name, expected, found):
        if expected is None or found is None or expected == found:
            return
        if expected == "float" and found == "int":
            return
        self.error(name, f"cannot put a {found} into {expected} variable '{name[1]}'")

    def analyze(self, statements):
        for node in statements:
            kind = node[0]
            if kind == "declare":
                _, var_type, name, value = node
                found = self.type_of(value) if value else None
                if name[1] in self.symbols:
                    self.error(name, f"variable '{name[1]}' is already declared")
                else:
                    self.symbols[name[1]] = var_type
                    self.check_assign(name, var_type, found)
            elif kind == "assign":
                _, name, value = node
                self.check_assign(name, self.lookup(name), self.type_of(value))
            elif kind == "read":
                self.lookup(node[1])
            elif kind == "print":
                self.type_of(node[1])
            else:  # if / while
                _, keyword, condition, body, other = node
                found = self.type_of(condition)
                if found not in (None, "bool"):
                    self.error(keyword, f"the condition of '{kind}' must be bool, not {found}")
                self.analyze(body)
                self.analyze(other)
        return self.errors

    def type_of(self, node):
        """Return the type of an expression, or None if it is already wrong."""
        if node[0] == "literal":
            return node[1]
        if node[0] == "variable":
            return self.lookup(node[1])
        operator, op = node[1], node[1][1]
        if node[0] == "unary":
            found = self.type_of(node[2])
            valid = found == "bool" if op == "not" else found in NUMBERS
            if found and not valid:
                self.error(operator, f"'{op}' cannot be used on {found}")
                return None
            return found
        left, right = self.type_of(node[2]), self.type_of(node[3])
        if op in ("/", "%") and node[3][0] == "literal" and node[3][2] in ("0", "0.0"):
            self.error(operator, "division by zero")
        if left is None or right is None:
            return None
        numbers = left in NUMBERS and right in NUMBERS
        if op in ("and", "or") and left == right == "bool":
            return "bool"
        if op in ("==", "!=") and (left == right or numbers):
            return "bool"
        if op in ("<", "<=", ">", ">=") and numbers:
            return "bool"
        if op == "+" and left == right == "string":
            return "string"
        if op == "%" and left == right == "int":
            return "int"
        if op in ("+", "-", "*", "/") and numbers:
            return "float" if op == "/" or "float" in (left, right) else "int"
        self.error(operator, f"'{op}' cannot be used between {left} and {right}")
        return None
