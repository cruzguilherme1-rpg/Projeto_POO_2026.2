import json
from models.vendaItem import VendaItem
from models.dao import DAO

class VendaItemDAO(DAO):
    def __init__(self):
        super().__init__("VENDAITEM.json", VendaItem)
        
    def listar(self):
        Venda_itens = super().listar()
        VendaItem.sort(key = lambda x : x.get_id().casefold())
        return VendaItem