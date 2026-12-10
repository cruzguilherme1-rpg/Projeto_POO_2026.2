import streamlit as st
from services import Service
from templates.image_utils import mostrar_imagem


class LojaClienteUI:
    @staticmethod
    def main():
        st.header("Loja")
        if st.session_state.pop("resetar_uso_moedas", False):
            st.session_state["usar_moedas"] = False
        if "carrinho" not in st.session_state:
            st.session_state["carrinho"] = {}
        Service.definir_carrinho(
            st.session_state.get("usuario_id"),
            st.session_state["carrinho"],
        )
        resultado_compra = st.session_state.pop("compra_confirmada", None)
        if isinstance(resultado_compra, dict):
            st.success(
                "Compra confirmada! "
                f"Moedas gastas: {resultado_compra['moedas_gastas']:.2f}; "
                f"moedas ganhas: {resultado_compra['moedas_ganhas']:.2f}; "
                f"saldo restante: {resultado_compra['moedas_restantes']:.2f}. "
                f"Desconto: R$ {resultado_compra['desconto']:.2f}; "
                f"total pago: R$ {resultado_compra['total_pago']:.2f}."
            )
        elif resultado_compra:
            st.success("Compra confirmada! Ela está disponível em Meus pedidos.")

        aba_produtos, aba_carrinho, aba_pedidos = st.tabs(
            ["Produtos", "Meu carrinho", "Meus pedidos"]
        )
        with aba_produtos:
            LojaClienteUI.listar_produtos()
        with aba_carrinho:
            LojaClienteUI.visualizar_carrinho()
        with aba_pedidos:
            LojaClienteUI.listar_pedidos()

    @staticmethod
    def listar_produtos():
        produtos = Service.listar_produtos()
        if not produtos:
            st.info("Nenhum produto cadastrado.")
            return

        for produto in produtos:
            with st.container():
                st.subheader(produto.get_descricao())
                mostrar_imagem(produto.get_imagem(), produto.get_descricao())
                st.write(f"Preço: R$ {produto.get_preco():.2f}")
                st.write(f"Estoque disponível: {produto.get_estoque()}")

                if produto.get_estoque() == 0:
                    st.caption("Produto sem estoque.")
                    continue

                quantidade_no_carrinho = st.session_state["carrinho"].get(
                    produto.get_id(), 0
                )
                restante = produto.get_estoque() - quantidade_no_carrinho
                if restante <= 0:
                    st.caption("Todo o estoque disponível já está no carrinho.")
                    continue

                quantidade = st.number_input(
                    "Quantidade",
                    min_value=1,
                    max_value=restante,
                    value=1,
                    step=1,
                    key=f"quantidade_produto_{produto.get_id()}",
                )
                if st.button(
                    "Adicionar ao carrinho",
                    key=f"adicionar_produto_{produto.get_id()}",
                ):
                    st.session_state["carrinho"][produto.get_id()] = (
                        quantidade_no_carrinho + quantidade
                    )
                    st.success("Produto adicionado ao carrinho.")

    @staticmethod
    def visualizar_carrinho():
        carrinho = st.session_state["carrinho"]
        if not carrinho:
            st.info("Seu carrinho está vazio.")
            return

        produtos = {p.get_id(): p for p in Service.listar_produtos()}
        total = 0
        for id_produto, quantidade in list(carrinho.items()):
            produto = produtos.get(id_produto)
            if produto is None:
                st.warning(f"Produto {id_produto} não está mais cadastrado.")
                if st.button("Remover produto indisponível", key=f"remover_{id_produto}"):
                    del carrinho[id_produto]
                    st.rerun()
                continue

            subtotal = produto.get_preco() * quantidade
            total += subtotal
            col_produto, col_quantidade, col_remover = st.columns([3, 2, 1])
            with col_produto:
                mostrar_imagem(produto.get_imagem(), produto.get_descricao())
            col_produto.write(
                f"{produto.get_descricao()} — R$ {produto.get_preco():.2f} cada"
            )
            nova_quantidade = col_quantidade.number_input(
                "Quantidade",
                min_value=1,
                max_value=max(1, produto.get_estoque()),
                value=min(quantidade, max(1, produto.get_estoque())),
                step=1,
                key=f"quantidade_carrinho_{id_produto}",
            )
            if nova_quantidade != quantidade:
                carrinho[id_produto] = nova_quantidade
                st.rerun()
            col_produto.caption(f"Subtotal: R$ {subtotal:.2f}")
            if col_remover.button("Remover", key=f"remover_carrinho_{id_produto}"):
                del carrinho[id_produto]
                st.rerun()

        st.subheader(f"Total: R$ {total:.2f}")
        cliente = Service.listar_clientes(st.session_state["usuario_id"])
        saldo_moedas = cliente.get_moedas()
        st.caption(f"Saldo disponível: {saldo_moedas:.2f} moedas.")
        usar_moedas = st.checkbox(
            "Usar minhas moedas nesta compra",
            disabled=saldo_moedas <= 0,
            key="usar_moedas",
        )
        if usar_moedas:
            moedas_gastas, desconto, total_com_desconto = (
                Service.calcular_desconto_moedas(total, saldo_moedas)
            )
            st.info(
                f"Serão usadas {moedas_gastas:.2f} moedas, com desconto de "
                f"R$ {desconto:.2f}. Total após desconto: "
                f"R$ {total_com_desconto:.2f}."
            )

        if st.button("Confirmar compra", type="primary"):
            try:
                resultado = Service.finalizar_compra(
                    carrinho,
                    st.session_state["usuario_id"],
                    usar_moedas,
                )
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.session_state["carrinho"] = {}
                st.session_state["compra_confirmada"] = resultado
                st.session_state["resetar_uso_moedas"] = True
                st.rerun()

    @staticmethod
    def listar_pedidos():
        id_cliente = st.session_state["usuario_id"]
        pedidos = [
            venda
            for venda in Service.listar_vendas()
            if venda.get_id_cliente() == id_cliente
        ]
        if not pedidos:
            st.info("Você ainda não realizou pedidos.")
            return

        for pedido in reversed(pedidos):
            with st.expander(
                f"Pedido #{pedido.get_id()} — {pedido.get_data()} — "
                f"R$ {pedido.get_total():.2f} — {pedido.get_situacao()}"
            ):
                if pedido.get_desconto_moedas():
                    st.write(
                        f"Desconto aplicado: R$ "
                        f"{pedido.get_desconto_moedas():.2f} "
                        f"({pedido.get_moedas_gastas():.2f} moedas)."
                    )
                if pedido.get_moedas_ganhas():
                    st.write(
                        f"Moedas ganhas nesta compra: "
                        f"{pedido.get_moedas_ganhas():.2f}."
                    )
                itens = pedido.get_carrinho()
                if isinstance(itens, list) and itens:
                    for item in itens:
                        if isinstance(item, dict):
                            with st.container():
                                mostrar_imagem(
                                    item.get("imagem"), item.get("descricao")
                                )
                                st.write(f"Produto: {item.get('descricao', 'N/D')}")
                                st.write(f"Quantidade: {item.get('quantidade', 'N/D')}")
                                st.write(
                                    "Preço unitário: R$ "
                                    f"{float(item.get('preco_unitario', 0)):.2f}"
                                )
                                st.write(
                                    f"Subtotal: R$ {float(item.get('subtotal', 0)):.2f}"
                                )
                        else:
                            st.write(item)
                else:
                    st.write(itens)
