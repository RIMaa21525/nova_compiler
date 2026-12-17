"""Lexical analysis: turns Nova source code into tokens."""
import re

KEYWORDS = {"int", "float", "bool", "string", "print", "read", "if", "then",
            "else", "end", "while", "do", "and", "or", "not", "true", "false"}

# Order matters: the first pattern that matches wins.
RULES = [
    ("SPACE", r"[ \t\r]+"),
    ("NEWLINE", r"\n"),
    ("COMMENT", r"#[^\n]*"),
    ("BAD_NUMBER", r"\d+(\.\d+)?[A-Za-z_]\w*|\d+\.(?!\d)"),
    ("FLOAT", r"\d+\.\d+"),
    ("INT", r"\d+"),
    ("STRING", r'"[^"\n]*"'),
    ("BAD_STRING", r'"[^"\n]*'),
    ("ID", r"[A-Za-z_]\w*"),
    ("OPERATOR", r"==|!=|<=|>=|[+\-*/%<>=]"),
    ("SEPARATOR", r"[;()]"),
    ("UNKNOWN", r"."),
]
PATTERN = re.compile("|".join(f"(?P<{name}>{regex})" for name, regex in RULES))


def tokenize(code):
    """Return (tokens, errors). A token is (type, value, line, column)."""
    tokens, errors = [], []
    line, line_start = 1, 0
    for match in PATTERN.finditer(code):
        kind, value = match.lastgroup, match.group()
        column = match.start() - line_start + 1
        if kind == "NEWLINE":
            line, line_start = line + 1, match.end()
        elif kind in ("SPACE", "COMMENT"):
            continue
        elif kind in ("BAD_NUMBER", "BAD_STRING", "UNKNOWN"):
            message = {"BAD_NUMBER": "badly formed number",
                       "BAD_STRING": "string is not closed",
                       "UNKNOWN": "unknown character"}[kind]
            errors.append(f"Line {line}, column {column}: {message}: {value}")
        else:
            if kind == "ID" and value in KEYWORDS:
                kind = "KEYWORD"
            tokens.append((kind, value, line, column))
    tokens.append(("EOF", "end of file", line, len(code) - line_start + 1))
    return tokens, errors
