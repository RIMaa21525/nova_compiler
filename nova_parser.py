"""Syntax analysis: recursive descent parser, one method per grammar rule."""

TYPES = ("int", "float", "bool", "string")
STARTERS = TYPES + ("print", "read", "if", "while", "else", "end")


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    # ---------- helpers ----------
    def current(self):
        return self.tokens[self.pos]

    def check(self, *values):
        kind, value = self.current()[:2]
        return kind != "STRING" and value in values

    def advance(self):
        token = self.current()
        if token[0] != "EOF":
            self.pos += 1
        return token

    def fail(self, expected):
        _, value, line, column = self.current()
        raise ParseError(f"Line {line}, column {column}: expected {expected}, found '{value}'")

    def expect(self, value):
        if not self.check(value):
            self.fail(f"'{value}'")
        return self.advance()

    def expect_id(self):
        if self.current()[0] != "ID":
            self.fail("a variable name")
        return self.advance()

    def synchronize(self):
        """After an error, skip to the next statement so we can find more errors."""
        while self.current()[0] != "EOF":
            if self.check(*STARTERS) or self.advance()[1] == ";":
                return

    # ---------- statements ----------
    def parse(self):
        program = []
        while self.current()[0] != "EOF":
            program += self.block(stop=())
            if self.check("else", "end"):
                _, value, line, column = self.advance()
                self.errors.append(f"Line {line}, column {column}: '{value}' without a matching block")
        return program

    def block(self, stop):
        statements = []
        while self.current()[0] != "EOF" and not self.check("else", "end"):
            try:
                statements.append(self.statement())
            except ParseError as error:
                self.errors.append(str(error))
                self.synchronize()
        return statements

    def statement(self):
        if self.check(*TYPES):
            var_type = self.advance()[1]
            name = self.expect_id()
            value = None
            if self.check("="):
                self.advance()
                value = self.expression()
            self.expect(";")
            return ("declare", var_type, name, value)
        if self.check("print"):
            self.advance()
            value = self.expression()
            self.expect(";")
            return ("print", value)
        if self.check("read"):
            self.advance()
            name = self.expect_id()
            self.expect(";")
            return ("read", name)
        if self.check("if", "while"):
            return self.compound()
        if self.current()[0] == "ID":
            name = self.advance()
            self.expect("=")
            value = self.expression()
            self.expect(";")
            return ("assign", name, value)
        self.fail("a statement")

    def compound(self):
        keyword = self.advance()
        condition = self.expression()
        opener = "then" if keyword[1] == "if" else "do"
        if self.check(opener):
            self.advance()
        else:  # report it, but still read the block
            _, value, line, column = self.current()
            self.errors.append(f"Line {line}, column {column}: expected '{opener}', found '{value}'")
        body = self.block(stop=("else", "end"))
        other = []
        if keyword[1] == "if" and self.check("else"):
            self.advance()
            other = self.block(stop=("end",))
        self.expect("end")
        return (keyword[1], keyword, condition, body, other)

    # ---------- expressions (lowest priority first) ----------
    def binary(self, operators, next_rule):
        left = next_rule()
        while self.check(*operators):
            operator = self.advance()
            left = ("binary", operator, left, next_rule())
        return left

    def expression(self):
        return self.binary(("or",), self.and_expr)

    def and_expr(self):
        return self.binary(("and",), self.not_expr)

    def not_expr(self):
        if self.check("not"):
            return ("unary", self.advance(), self.not_expr())
        return self.comparison()

    def comparison(self):
        left = self.sum()
        if self.check("==", "!=", "<", "<=", ">", ">="):
            operator = self.advance()
            left = ("binary", operator, left, self.sum())
        return left

    def sum(self):
        return self.binary(("+", "-"), self.term)

    def term(self):
        return self.binary(("*", "/", "%"), self.unary)

    def unary(self):
        if self.check("-"):
            return ("unary", self.advance(), self.unary())
        return self.primary()

    def primary(self):
        kind, value = self.current()[:2]
        if kind in ("INT", "FLOAT", "STRING"):
            self.advance()
            return ("literal", kind.lower(), value)
        if value in ("true", "false"):
            self.advance()
            return ("literal", "bool", value)
        if kind == "ID":
            return ("variable", self.advance())
        if self.check("("):
            self.advance()
            inside = self.expression()
            self.expect(")")
            return inside
        self.fail("a value")
