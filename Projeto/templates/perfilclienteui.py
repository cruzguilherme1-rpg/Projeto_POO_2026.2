import streamlit as st
from services import Service
import time

class PerfilClienteUI:
    def main():
        st.header("Meus Dados")
        op = Service.listar_clientes(st.session_state["usuario_id"])
        nome = st.text_input("Novo nome", op.get_nome())
        email = st.text_input("Novo e-mail", op.get_email())
        fone = st.text_input("Novo fone", op.get_fone())
        senha = st.text_input("Nova senha (deixe em branco para manter)", type="password")
        if st.button("Atualizar"):
            try:
                Service.atualizar_cliente(
                    op.get_id(), nome, email, fone, senha or None
                )
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.success("Dados atualizados com sucesso")
                time.sleep(2)
                st.rerun()