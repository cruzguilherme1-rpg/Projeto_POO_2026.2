import streamlit as st
import pandas as pd
import time
from services import Service
from templates.image_utils import imagem_enviada, mostrar_imagem

class ManterProdutoUI:
    def main():
        st.header("Cadastro de produtos")
        tab1, tab2, tab3, tab4 = st.tabs(["Inserir produto", "Listar produtos", "Atualizar produto", "Excluir produto"])
        with tab1: ManterProdutoUI.inserir_produto()
        with tab2: ManterProdutoUI.listar_produtos()
        with tab3: ManterProdutoUI.atualizar_produto()
        with tab4: ManterProdutoUI.excluir_produto()

    def inserir_produto():
        nome = st.text_input("Informe o nome: ")
        preco = st.number_input("Informe o preço: ", min_value=0.0, step=0.01, format="%.2f")
        quantidade = st.number_input("Informe a quantidade: ", min_value=1, step=1)
        id_categoria = st.number_input("Informe o ID da categoria do produto: ", min_value=1, step=1)
        arquivo_imagem = st.file_uploader(
            "Imagem do produto", type=["png", "jpg", "jpeg", "webp"]
        )
        if st.button("Inserir produto"):
            try:
                imagem, imagem_mime = imagem_enviada(arquivo_imagem)
                Service.inserir_produto(
                    nome, preco, quantidade, id_categoria, imagem, imagem_mime
                )
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.success("produto inserido com sucesso!")
                time.sleep(2)
                st.rerun()

    def listar_produtos():
        produtos = Service.listar_produtos()
        if len(produtos) == 0: st.write("Nenhum produto cadastrado.")
        else:
            list_produtos = []
            for obj in produtos: list_produtos.append(obj.to_json())
            df = pd.DataFrame(list_produtos)
            st.dataframe(df)

    def atualizar_produto():
        produtos = Service.listar_produtos()
        if len(produtos) == 0: st.write("nenhum produto cadastrado.")
        else:
            op = st.selectbox("Selecione o produto para atualizar", produtos)
            mostrar_imagem(op.get_imagem(), op.get_descricao())
            nome = st.text_input("Informe o nome: ", op.get_descricao())
            preco = st.number_input("Informe o preço: ", min_value=0.0, value=float(op.get_preco()), step=0.01, format="%.2f")
            quantidade = st.number_input("Informe a quantidade: ", min_value=0, value=int(op.get_estoque()), step=1)
            id_categoria = st.number_input("Informe o ID da categoria do produto: ", min_value=1, value=int(op.get_id_categoria()), step=1)
            arquivo_imagem = st.file_uploader(
                "Substituir imagem do produto",
                type=["png", "jpg", "jpeg", "webp"],
                key=f"imagem_produto_{op.get_id()}",
            )
            if st.button("Atualizar produto"):
                try:
                    imagem, imagem_mime = imagem_enviada(arquivo_imagem)
                    Service.atualizar_produto(
                        op.get_id(), nome, preco, quantidade, id_categoria,
                        imagem, imagem_mime
                    )
                except ValueError as erro:
                    st.error(str(erro))
                else:
                    st.success("produto atualizado com sucesso!")
                    time.sleep(2)
                    st.rerun()

    def excluir_produto():
        produtos = Service.listar_produtos()
        if len(produtos) == 0: st.write("nenhum produto cadastrado.")
        else:
            op = st.selectbox("Selecione o produto para excluir", produtos)
            if st.button("Excluir produto"):
                try:
                    Service.excluir_produto(op.get_id())
                except ValueError as erro:
                    st.error(str(erro))
                else:
                    st.success("produto excluído com sucesso!")
                    time.sleep(2)
                    st.rerun()