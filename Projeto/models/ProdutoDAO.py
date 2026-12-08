import json
from models.Produto import Produtos
from models.dao import DAO

class ProdutoDAO(DAO):
    def __init__(self):
        super().__init__("PRODUTO.json",Produtos)
       

    def listar(self):
        produtos = super().listar()
        produtos.sort(key = lambda x : x.get_id().casefold())
        return produtos