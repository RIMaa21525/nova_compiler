"""Interactive application (Streamlit)."""
import streamlit as st

from lexer import tokenize
from nova_parser import Parser
from semantic import SemanticAnalyzer

EXAMPLE = '''int age;
read age;
float price = 10 * 1.5;
if age >= 18 then
    print "adult";
else
    print "child";
end
while age < 20 do
    age = age + 1;
end
'''

st.set_page_config(page_title="Nova Compiler", page_icon="✨", layout="wide")
st.title("Nova Compiler")
code = st.text_area("Source code", EXAMPLE, height=320)

if st.button("Analyze", type="primary"):
    tokens, lexical = tokenize(code)
    parser = Parser(tokens)
    tree = parser.parse()
    can_check = not lexical and not parser.errors
    semantic = SemanticAnalyzer().analyze(tree) if can_check else []

    st.subheader("Results")
    for name, errors in (("Lexical", lexical), ("Syntax", parser.errors), ("Semantic", semantic)):
        if name == "Semantic" and not can_check:
            st.info("Semantic analysis: fix lexical and syntax errors first.")
        elif errors:
            st.error(f"{name} errors ({len(errors)})\n\n" + "\n\n".join(f"`{e}`" for e in errors))
        else:
            st.success(f"{name} analysis: no errors")

    st.subheader("Tokens")
    st.dataframe([{"Type": t, "Value": v, "Line": l, "Column": c}
                  for t, v, l, c in tokens[:-1]], use_container_width=True)
