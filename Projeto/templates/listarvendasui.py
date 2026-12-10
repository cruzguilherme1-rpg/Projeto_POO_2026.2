import pandas as pd
import streamlit as st

from services import Service
from templates.image_utils import mostrar_imagem


class ListarVendasUI:
    @staticmethod
    def main():
        st.header("Vendas")
        vendas = Service.listar_vendas()
        if not vendas:
            st.info("Nenhuma venda cadastrada.")
            return

        clientes = {cliente.get_id(): cliente for cliente in Service.listar_clientes()}
        entregadores = {
            entregador.get_id(): entregador
            for entregador in Service.listar_entregadores()
        }
        linhas = []
        for venda in reversed(vendas):
            cliente = clientes.get(venda.get_id_cliente())
            entregador = entregadores.get(venda.get_id_entregador())
            nome_cliente = (
                cliente.get_nome()
                if cliente is not None
                else f"Cliente #{venda.get_id_cliente()}"
            )
            nome_entregador = (
                entregador.get_nome() if entregador is not None else "Não atribuído"
            )
            linhas.append({
                "ID": venda.get_id(),
                "Data": venda.get_data(),
                "Cliente": nome_cliente,
                "ID Cliente": venda.get_id_cliente(),
                "Total": float(venda.get_total()),
                "Desconto moedas": float(venda.get_desconto_moedas()),
                "Moedas gastas": float(venda.get_moedas_gastas()),
                "Moedas ganhas": float(venda.get_moedas_ganhas()),
                "Situação": venda.get_situacao(),
                "Entregador": nome_entregador,
            })

        st.dataframe(pd.DataFrame(linhas), use_container_width=True)

        st.subheader("Itens das vendas")
        for venda in reversed(vendas):
            cliente = clientes.get(venda.get_id_cliente())
            nome_cliente = (
                cliente.get_nome()
                if cliente is not None
                else f"Cliente #{venda.get_id_cliente()}"
            )
            with st.expander(
                f"Venda #{venda.get_id()} - {nome_cliente} - "
                f"{venda.get_data()} - R$ {float(venda.get_total()):.2f} - "
                f"{venda.get_situacao()} - "
                f"Moedas gastas: {venda.get_moedas_gastas():.2f}, "
                f"ganhas: {venda.get_moedas_ganhas():.2f}"
            ):
                if venda.get_desconto_moedas():
                    st.write(
                        f"Subtotal: R$ {float(venda.get_subtotal()):.2f} — "
                        f"Desconto em moedas: "
                        f"R$ {float(venda.get_desconto_moedas()):.2f}"
                    )
                itens = venda.get_carrinho()
                if isinstance(itens, list) and itens:
                    for item in itens:
                        if isinstance(item, dict):
                            mostrar_imagem(item.get("imagem"), item.get("descricao"))
                            st.write(
                                f"{item.get('descricao', 'Produto')} — "
                                f"{item.get('quantidade', 0)} unidade(s) — "
                                f"R$ {float(item.get('subtotal', 0)):.2f}"
                            )
                        else:
                            st.write(item)
                else:
                    st.write(itens)
