from templates.manterclienteui import ManterClienteUI
from templates.manterprodutoui import ManterProdutoUI
from templates.mantercategoriaui import ManterCategoriaUI
from templates.reajustarprodutoui import ReajustarProdtuoUI
from templates.abrircontaui import AbrirContaUI
from templates.loginui import LoginUI
from templates.perfilclienteui import PerfilClienteUI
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
        if op == "Abrir Conta": PerfilClienteUI.main()

    def menu_cliente(): 
        op = st.sidebar.selectbox("Menu",["Meus Dados"])
        if op == "Meus Dados": PerfilClienteUI.main()

    def sair_do_sistema():
        if st.sidebar.button("Sair"):
            del st.session.state["usuario_id"]
            del st.session_state["usuario_nome"]
        
    
    def sidebar():
        if "usuari_id" not in st.session_state:
            IndexUI.menu_admin()

        else:
            admin = st.session_state["usuario_nome"] == "admin"
            st.sidebar.write("Bem-vino(a), " + st.session_state["usuario_nome"] )
            if admin: IndexUI.menu_admin()
            else: IndexUI.menu_cliente()
            IndexUI.sair_do_sistema()

    def main():
        Service.cliente_criar_admin()
        
        IndexUI.sidebar()

IndexUI.main()