import base64

import streamlit as st


def mostrar_imagem(imagem, legenda=None):
    if imagem:
        st.image(base64.b64decode(imagem, validate=True), caption=legenda)


def imagem_enviada(arquivo):
    if arquivo is None:
        return None, None
    return base64.b64encode(arquivo.getvalue()).decode("ascii"), arquivo.type
