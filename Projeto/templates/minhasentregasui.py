import time

import streamlit as st

from services import Service
from templates.image_utils import mostrar_imagem


class MinhasEntregasUI:
    @staticmethod
    def main():
        st.header("Minhas Entregas")
        id_entregador = st.session_state["usuario_id"]
        entregas = Service.listar_entregas_entregador(id_entregador)
        if not entregas:
            st.info("Você ainda não possui pedidos atribuídos.")
            return

        clientes = {cliente.get_id(): cliente for cliente in Service.listar_clientes()}
        for pedido in reversed(entregas):
            cliente = clientes.get(pedido.get_id_cliente())
            nome_cliente = (
                cliente.get_nome()
                if cliente is not None
                else f"Cliente #{pedido.get_id_cliente()}"
            )
            with st.expander(
                f"Pedido #{pedido.get_id()} — {nome_cliente} — "
                f"{pedido.get_data()} — {pedido.get_situacao()}"
            ):
                st.write(f"Total: R$ {float(pedido.get_total()):.2f}")
                itens = pedido.get_carrinho()
                if isinstance(itens, list):
                    for item in itens:
                        if not isinstance(item, dict):
                            st.write(item)
                            continue
                        mostrar_imagem(item.get("imagem"), item.get("descricao"))
                        st.write(
                            f"{item.get('descricao', 'Produto')} — "
                            f"{item.get('quantidade', 0)} unidade(s) — "
                            f"R$ {float(item.get('subtotal', 0)):.2f}"
                        )
                else:
                    st.write(itens)

                if pedido.get_situacao() == "Pedido enviado":
                    if st.button(
                        "Confirmar entrega",
                        key=f"confirmar_entrega_{pedido.get_id()}",
                    ):
                        try:
                            Service.confirmar_entrega(
                                pedido.get_id(), id_entregador
                            )
                        except ValueError as erro:
                            st.error(str(erro))
                        else:
                            st.success("Entrega confirmada.")
                            time.sleep(1)
                            st.rerun()
