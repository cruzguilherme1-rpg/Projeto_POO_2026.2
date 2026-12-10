import time

import pandas as pd
import streamlit as st

from services import Service


class ManterEntregadorUI:
    @staticmethod
    def main():
        st.header("Cadastro de Entregadores")
        abas = st.tabs(["Cadastrar", "Listar", "Atualizar", "Excluir"])
        with abas[0]:
            ManterEntregadorUI.inserir()
        with abas[1]:
            ManterEntregadorUI.listar()
        with abas[2]:
            ManterEntregadorUI.atualizar()
        with abas[3]:
            ManterEntregadorUI.excluir()

    @staticmethod
    def inserir():
        nome = st.text_input("Nome", key="entregador_novo_nome")
        email = st.text_input("E-mail", key="entregador_novo_email")
        fone = st.text_input("Telefone", key="entregador_novo_fone")
        senha = st.text_input(
            "Senha", type="password", key="entregador_novo_senha"
        )
        if st.button("Cadastrar entregador"):
            try:
                Service.inserir_cliente(nome, email, fone, senha, "entregador")
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.success("Entregador cadastrado com sucesso.")
                time.sleep(1)
                st.rerun()

    @staticmethod
    def listar():
        entregadores = Service.listar_entregadores()
        if not entregadores:
            st.info("Nenhum entregador cadastrado.")
            return
        st.dataframe(
            pd.DataFrame([
                {
                    "ID": entregador.get_id(),
                    "Nome": entregador.get_nome(),
                    "E-mail": entregador.get_email(),
                    "Telefone": entregador.get_fone(),
                }
                for entregador in entregadores
            ]),
            use_container_width=True,
        )

    @staticmethod
    def atualizar():
        entregadores = Service.listar_entregadores()
        if not entregadores:
            st.info("Nenhum entregador cadastrado.")
            return
        entregador = st.selectbox("Entregador", entregadores, key="editar_entregador")
        nome = st.text_input("Nome", entregador.get_nome(), key="editar_entregador_nome")
        email = st.text_input("E-mail", entregador.get_email(), key="editar_entregador_email")
        fone = st.text_input("Telefone", entregador.get_fone(), key="editar_entregador_fone")
        senha = st.text_input(
            "Nova senha (opcional)",
            type="password",
            key="editar_entregador_senha",
        )
        if st.button("Atualizar entregador"):
            try:
                Service.atualizar_entregador(
                    entregador.get_id(), nome, email, fone, senha or None
                )
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.success("Entregador atualizado com sucesso.")
                time.sleep(1)
                st.rerun()

    @staticmethod
    def excluir():
        entregadores = Service.listar_entregadores()
        if not entregadores:
            st.info("Nenhum entregador cadastrado.")
            return
        entregador = st.selectbox(
            "Entregador para excluir", entregadores, key="excluir_entregador"
        )
        if st.button("Excluir entregador"):
            try:
                Service.excluir_entregador(entregador.get_id())
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.success("Entregador excluído com sucesso.")
                time.sleep(1)
                st.rerun()
