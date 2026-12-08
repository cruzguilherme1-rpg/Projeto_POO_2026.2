import json
from models.categoria import Categoria
from models.dao import DAO

class CategoriaDAO(DAO):
    def __init__(self):
        super().__init__("CATEGORIA.json", Categoria)
        

    def listar(self):
        categorias = super().listar()
        categorias.sort(key = lambda x : x.get_id().casefold())
        return categorias