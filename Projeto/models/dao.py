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
        return self._objetos

    def listar_id(self, id):
        self.__abrir()
        for obj in self._objetos:
            if obj.get_id() == id: return obj
        return None

    def atualizar(self, obj):
        aux = self.listar_id(obj.get_id())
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
        self._objetos = []
        try:
            with open(self.__arquivo, mode="r", encoding="utf-8") as arquivo:
                conteudo = arquivo.read().strip()
        except FileNotFoundError:
            conteudo = ""
        if not conteudo:
            return
        objetos_json = json.loads(conteudo)
        for obj in objetos_json:
            self._objetos.append(self.__classe.from_json(obj))

    def __salvar(self):
        with open(self.__arquivo, mode="w", encoding="utf-8") as arquivo:
            json.dump(self._objetos, arquivo, default=self.__classe.to_json, indent=2)