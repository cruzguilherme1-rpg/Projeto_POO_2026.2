import time

import streamlit as st

from services import Service


class DistribuirEntregaUI:
    @staticmethod
    def main():
        st.header("Distribuir Entrega")
        pedidos = [
            venda for venda in Service.listar_vendas()
            if venda.get_situacao() == "Pedido realizado"
        ]
        entregadores = Service.listar_entregadores()
        if not pedidos:
            st.info("Não há pedidos aguardando distribuição.")
            return
        if not entregadores:
            st.warning("Cadastre um entregador antes de distribuir pedidos.")
            return

        pedido = st.selectbox(
            "Pedido",
            pedidos,
            format_func=lambda venda: (
                f"Pedido #{venda.get_id()} — {venda.get_data()} — "
                f"R$ {float(venda.get_total()):.2f}"
            ),
        )
        entregador = st.selectbox(
            "Entregador",
            entregadores,
            format_func=lambda pessoa: (
                f"{pessoa.get_nome()} (#{pessoa.get_id()})"
            ),
        )
        if st.button("Atribuir pedido", type="primary"):
            try:
                Service.distribuir_entrega(pedido.get_id(), entregador.get_id())
            except ValueError as erro:
                st.error(str(erro))
            else:
                st.success("Pedido atribuído e marcado como enviado.")
                time.sleep(1)
                st.rerun()
