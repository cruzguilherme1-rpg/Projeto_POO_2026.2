import json

class DAO: 
    def __init__(self, arquivo, classe):
        self.__arquivo = arquivo
        self.__classe = classe 
        self._objetos = []

    def inserir(self, obj):
        self.__abrir()
        id = 0 
        if len(self._objetos) != 0:
            id = max(self._objetos, key = lambda x : x.get_id()).get_id()
            obj.set_id(id+1)
            self._objetos.append(obj)
            self.__salvar()

    def listar(self):
        self.__abrir()
        return self._objetos()

    def listar_id(self):
        self.__abrir()
        for obj in self._objetos:
            if obj.get_id() == id: return obj
        return None

    def atualizar(self, obj):
        aux = self.listar_id(obj.getid())
        if aux != None:
            self._objetos.remove(aux)
            self._objetos.append(obj)
            self.__salvar()

    def excluir(self, id):
        aux = self.listar_id(id)
        if aux != None:
            self._objetos.remove(aux)
            self.__salvar()

    def __abrir(self):
        self.__objetos = []
        arquivo = open(self.__arquivo, mode="r")
        objetos_json = json.load(arquivo)
        for obj in objetos_json:
            self._objetos.append(self.__classe.from_json(obj))
        arquivo.close()

    def __salvar(self):
        arquivo = open(self.__arquivo, mode="w")
        json.dump(self._objetos, arquivo, default= self.__classe.to_json, indent= 2)
        arquivo.close()