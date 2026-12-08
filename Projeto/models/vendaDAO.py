import json
from models.vendas import Venda
from models.dao import DAO

class VendaDAO(DAO):
    def __init__(self):
        super().__init__("Venda_pr.json", Venda)
        
    def listar(self):
        vendas = super().listar()
        vendas.sort(key = lambda x : x.get_id().casefold())
        return vendas
    