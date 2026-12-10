from datetime import datetime
from models.vendaItem import VendaItem

class Venda:
    SITUACOES = ("Pedido realizado", "Pedido enviado", "Pedido entregue")

    def __init__(
        self, id, data, carrinho, total, id_cliente,
        situacao="Pedido realizado", id_entregador=None,
        subtotal=None, desconto_moedas=0.0, moedas_gastas=0.0, moedas_ganhas=0.0
    ):
        self.set_id(id)
        self.set_data(data)
        self.__carrinho = carrinho
        self.__total = total
        self.set_id_cliente(id_cliente)
        self.set_situacao(situacao)
        self.set_id_entregador(id_entregador)
        self.__subtotal = total if subtotal is None else subtotal
        self.__desconto_moedas = desconto_moedas
        self.__moedas_gastas = moedas_gastas
        self.__moedas_ganhas = moedas_ganhas

    def __str__(self):
        return f"ID: {self.__id} - Data: {self.__data} - Carrinho: {self.__carrinho} - Total: {self.__total} - ID Cliente: {self.__id_cliente}"

    def set_id(self, id):
        if id < 0:
            raise ValueError("ID não pode ser negativo")
        self.__id = id

    def set_data(self, data):
        if data is None:
            data = datetime.now()
        elif isinstance(data, str):
            data = datetime.strptime(data, "%d/%m/%Y %H:%M:%S")
        if data > datetime.now():
            raise ValueError("Data não pode ser futura")
        self.__data = data.strftime("%d/%m/%Y %H:%M:%S")

    def set_carrinho(self, carrinho):
        if carrinho == True: 
            carrinho =  VendaItem.get_preco() * VendaItem.get_quantidade()  
            self.__carrinho = carrinho

    def set_total(self, total, carrinho):
        if carrinho == True:
            total = carrinho
            self.__total = total
        if total < 0.0:
            raise ValueError("Total não pode ser negativo")
        if carrinho == False: return f"Total não calculado, pois o carrinho está desligado"
            

    def set_id_cliente(self, id_cliente):
        if id_cliente < 0:
            raise ValueError("ID do cliente não pode ser negativo")
        self.__id_cliente = id_cliente

    def set_situacao(self, situacao):
        if situacao not in self.SITUACOES:
            raise ValueError("Situação de pedido inválida.")
        self.__situacao = situacao

    def set_id_entregador(self, id_entregador):
        if id_entregador is not None and id_entregador < 0:
            raise ValueError("ID do entregador não pode ser negativo.")
        self.__id_entregador = id_entregador

    def get_id(self): return self.__id
    def get_data(self): return self.__data
    def get_carrinho(self): return self.__carrinho
    def get_total(self): return self.__total
    def get_id_cliente(self): return self.__id_cliente
    def get_situacao(self): return self.__situacao
    def get_id_entregador(self): return self.__id_entregador
    def get_subtotal(self): return self.__subtotal
    def get_desconto_moedas(self): return self.__desconto_moedas
    def get_moedas_gastas(self): return self.__moedas_gastas
    def get_moedas_ganhas(self): return self.__moedas_ganhas

    def to_json(self):
        Venda_pr = {}
        Venda_pr["id"] = self.__id
        Venda_pr["data"] = self.__data 
        Venda_pr["carrinho"] = self.__carrinho
        Venda_pr["total"] = self.__total
        Venda_pr["id_cliente"] = self.__id_cliente
        Venda_pr["situacao"] = self.__situacao
        Venda_pr["id_entregador"] = self.__id_entregador
        Venda_pr["subtotal"] = self.__subtotal
        Venda_pr["desconto_moedas"] = self.__desconto_moedas
        Venda_pr["moedas_gastas"] = self.__moedas_gastas
        Venda_pr["moedas_ganhas"] = self.__moedas_ganhas
        return Venda_pr

    @staticmethod
    def from_json(Venda_pr):
        return Venda(
            Venda_pr["id"],
            Venda_pr["data"],
            Venda_pr["carrinho"],
            Venda_pr["total"],
            Venda_pr["id_cliente"],
            Venda_pr.get("situacao", "Pedido realizado"),
            Venda_pr.get("id_entregador"),
            Venda_pr.get("subtotal", Venda_pr["total"]),
            Venda_pr.get("desconto_moedas", 0),
            Venda_pr.get("moedas_gastas", 0),
            Venda_pr.get("moedas_ganhas", 0),
        )