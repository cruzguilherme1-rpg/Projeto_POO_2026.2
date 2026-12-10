import streamlit as st
from services import Service
import time 

class AbrirContaUI:
    def main():
        st.header("Abrir Conta no Sistema")
        nome = st.text_input("Informe o nome")
        email = st.text_input("Informe o e-mail")
        fone = st.text_input("Informe o fone")
        senha = st.text_input("Informe a senha", type="password")
        tipo = st.selectbox(
            "Tipo de conta", ["cliente", "entregador"],
            format_func=lambda valor: "Entregador" if valor == "entregador" else "Cliente",
        )
        if st.button("Inserir"):
            if not senha:
                st.error("Informe uma senha para criar a conta.")
                return
            try:
                Service.inserir_cliente(nome, email, fone, senha, tipo)
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.success("Conta criada com sucesso")
                time.sleep(2)
                st.rerun()