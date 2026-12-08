import json
from models.Cliente import Cliente
from models.dao import DAO

class ClienteDAO(DAO):
    def __init__(self):
        super().__init__("clientes.json", Cliente)
       
    def listar(self):
        clientes = super().listar()
        clientes.sort(key = lambda x : x.get_nome().casefold())
        return clientes