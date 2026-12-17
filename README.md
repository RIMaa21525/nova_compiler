# Nova Compiler

A simplified compiler (lexical, syntax and semantic analysis) for **Nova**, our own mini programming language, with an interactive Streamlit application.

Module: Compilation — L3. Authors: *<student 1>*, *<student 2>*.

## Features

- Source code editor and **Analyze** button
- Lexical analysis: token table (type, value, line, column) and lexical errors
- Syntax analysis: recursive descent parser, several errors reported in one run
- Semantic analysis: undeclared variables, type compatibility, invalid operations
- Error panel per phase

Language reference and formal grammar: [`docs/LANGUAGE.md`](docs/LANGUAGE.md)

## Project structure

```
app.py            Streamlit interface
lexer.py          lexical analysis
nova_parser.py    syntax analysis (recursive descent)
semantic.py       semantic analysis
tests/            unit tests (valid and invalid programs)
examples/         sample Nova programs
docs/             language documentation and test report
Dockerfile        container image
```

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501

## Run with Docker

```bash
docker build -t nova-compiler .
docker run -p 8501:8501 nova-compiler
```

Open http://localhost:8501

## Tests

```bash
python -m unittest discover -s tests -v
```

Sample programs to paste in the editor are in `examples/`
(`valid.nova`, `lexical_error.nova`, `syntax_error.nova`, `semantic_error.nova`).
Results are summarised in [`docs/TESTS.md`](docs/TESTS.md).
