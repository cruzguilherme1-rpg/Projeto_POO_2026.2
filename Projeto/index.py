from templates.manterclienteui import ManterClienteUI
from templates.manterprodutoui import ManterProdutoUI
from templates.mantercategoriaui import ManterCategoriaUI
from templates.reajustarprodutoui import ReajustarProdtuoUI
from templates.abrircontaui import AbrirContaUI
from templates.loginui import LoginUI
from templates.perfilclienteui import PerfilClienteUI
from templates.lojaclienteui import LojaClienteUI
import streamlit as st 
from services import Service

class IndexUI:

    def menu_admin():
        op = st.sidebar.selectbox("Menu", ["Cadastro de Cliente", "Cadastro de Produto", "Reajustes", "Cadastro de Categoria"])
        if op == "Cadastro de Cliente": ManterClienteUI.main()
        if op == "Cadastro de Produto": ManterProdutoUI.main()
        if op == "Reajustes": ReajustarProdtuoUI.main()
        if op == "Cadastro de Categoria": ManterCategoriaUI.main()

    def menu_visitante():
        op = st.sidebar.selectbox("Menu", ["Entrar no sistema", "Abrir Conta"])
        if op == "Entrar no sistema": LoginUI.main()
        if op == "Abrir Conta": AbrirContaUI.main()

    def menu_cliente(): 
        op = st.sidebar.selectbox("Menu", ["Loja", "Meus Dados"])
        if op == "Loja": LojaClienteUI.main()
        if op == "Meus Dados": PerfilClienteUI.main()

    def sair_do_sistema():
        if st.sidebar.button("Sair"):
            del st.session_state["usuario_id"]
            del st.session_state["usuario_nome"]
            st.rerun()
        
    
    def sidebar():
        if "usuario_id" not in st.session_state:
            IndexUI.menu_visitante()

        else:
            admin = st.session_state["usuario_nome"] == "admin"
            st.sidebar.write("Bem-vindo(a), " + st.session_state["usuario_nome"] )
            if admin: IndexUI.menu_admin()
            else: IndexUI.menu_cliente()
            IndexUI.sair_do_sistema()

    def main():
        Service.cliente_criar_admin()
        
        IndexUI.sidebar()

IndexUI.main()