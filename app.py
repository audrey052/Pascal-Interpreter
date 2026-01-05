import streamlit as st

import simple_statement
import arithmetic_expression
import if_with_block
import looping_if_block

st.set_page_config(page_title="Pascal Interpreter", layout="centered")

st.title("🧠 Simple Pascal Interpreter")
st.caption("Upload file .pas dan jalankan sesuai fitur yang dipilih")

mode = st.selectbox(
    "Pilih fitur interpreter:",
    (
        "1. Simple Statement",
        "2. Arithmetic Expression",
        "3. Conditional IF with Block",
        "4. Looping with IF Block",
    )
)

uploaded = st.file_uploader("Upload file Pascal (.pas)", type=["pas"])

if uploaded:
    source = uploaded.read().decode("utf-8")

    st.subheader("📄 Source Code")
    st.code(source, language="pascal")

    if st.button("▶ Run"):
        try:
            if mode.startswith("1"):
                result = simple_statement.run_pascal_code(source)
            elif mode.startswith("2"):
                result = arithmetic_expression.run_pascal_code(source)
            elif mode.startswith("3"):
                result = if_with_block.run_pascal_code(source)
            else:
                result = looping_if_block.run_pascal_code(source)

            st.subheader("✅ Output")
            st.text(result if result else "(no output)")

        except Exception as e:
            st.subheader("❌ Error")
            st.error(str(e))
