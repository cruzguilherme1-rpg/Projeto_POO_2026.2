from datetime import datetime
from models.Cliente import Cliente
from models.ClienteDAO import ClienteDAO
from models.vendas import Venda
from models.vendaDAO import VendaDAO
from models.Produto import Produtos
from models.ProdutoDAO import ProdutoDAO
from models.categoria import Categoria
from models.categoriaDAO import CategoriaDAO


#coisas do cliente
class Service:
    _carrinhos_por_cliente = {}

    @staticmethod
    def _texto_normalizado(texto):
        return str(texto).strip().casefold()

    @staticmethod
    def definir_carrinho(id_cliente, carrinho):
        carrinho = dict(carrinho or {})
        if carrinho:
            Service._carrinhos_por_cliente[id_cliente] = dict(carrinho)
        else:
            Service._carrinhos_por_cliente.pop(id_cliente, None)

    @staticmethod
    def inserir_cliente(nome, email, fone, senha="", tipo="cliente"):
        email_normalizado = Service._texto_normalizado(email)
        if any(
            Service._texto_normalizado(cliente.get_email()) == email_normalizado
            for cliente in Service.listar_clientes()
        ):
            raise ValueError("Já existe um cliente cadastrado com este e-mail.")
        c = Cliente(0, nome, email, fone, senha, tipo)
        ClienteDAO().inserir(c)

    @staticmethod
    def listar_clientes(id=None):
        dao = ClienteDAO()
        if id is not None:
            return dao.listar_id(id)
        return dao.listar()

    @staticmethod
    def atualizar_cliente(id, nome, email, fone, senha=None):
        atual = ClienteDAO().listar_id(id)
        if senha is None:
            senha = atual.get_senha() if atual is not None else ""
        email_normalizado = Service._texto_normalizado(email)
        if any(
            cliente.get_id() != id
            and Service._texto_normalizado(cliente.get_email()) == email_normalizado
            for cliente in Service.listar_clientes()
        ):
            raise ValueError("Já existe um cliente cadastrado com este e-mail.")
        tipo = atual.get_tipo() if atual is not None else "cliente"
        c = Cliente(id, nome, email, fone, senha, tipo)
        ClienteDAO().atualizar(c)

    @staticmethod
    def excluir_cliente(id):
        carrinho = Service._carrinhos_por_cliente.get(id)
        if carrinho:
            raise ValueError("Não é possível excluir um cliente com carrinho cadastrado.")
        if any(venda.get_id_cliente() == id for venda in Service.listar_vendas()):
            raise ValueError("Não é possível excluir um cliente com vendas cadastradas.")
        ClienteDAO().excluir(id)

#coisas das vendas

    @staticmethod
    def inserir_venda(carrinho, total, id_cliente):
        if isinstance(carrinho, dict):
            produtos = {p.get_id(): p for p in Service.listar_produtos()}
            for id_produto, quantidade in carrinho.items():
                produto = produtos.get(id_produto)
                if produto is None:
                    raise ValueError(f"O produto {id_produto} não está mais disponível.")
                if quantidade < 1 or quantidade > produto.get_estoque():
                    raise ValueError(
                        f"Estoque insuficiente para {produto.get_descricao()}."
                    )
        v = Venda(0, datetime.now(), carrinho, total, id_cliente)
        VendaDAO().inserir(v)

    @staticmethod
    def finalizar_compra(carrinho, id_cliente):
        produtos = {p.get_id(): p for p in Service.listar_produtos()}
        itens_pedido = []
        itens_estoque = []

        for id_produto, quantidade in carrinho.items():
            produto = produtos.get(id_produto)
            if produto is None:
                raise ValueError(f"O produto {id_produto} não está mais disponível.")
            if quantidade < 1 or quantidade > produto.get_estoque():
                raise ValueError(
                    f"Estoque insuficiente para {produto.get_descricao()}."
                )

            preco = produto.get_preco()
            itens_pedido.append({
                "id_produto": id_produto,
                "descricao": produto.get_descricao(),
                "quantidade": quantidade,
                "preco_unitario": preco,
                "subtotal": preco * quantidade,
                "imagem": produto.get_imagem(),
                "imagem_mime": produto.get_imagem_mime(),
            })
            itens_estoque.append((produto, quantidade))

        if not itens_pedido:
            raise ValueError("O carrinho está vazio.")

        total = sum(item["subtotal"] for item in itens_pedido)
        Service.inserir_venda(itens_pedido, total, id_cliente)

        for produto, quantidade in itens_estoque:
            Service.atualizar_produto(
                produto.get_id(),
                produto.get_descricao(),
                produto.get_preco(),
                produto.get_estoque() - quantidade,
                produto.get_id_categoria(),
            )
        Service.definir_carrinho(id_cliente, {})
    
    @staticmethod
    def listar_vendas():
        return VendaDAO().listar()

    @staticmethod
    def listar_vendas_por_id(id):
        return VendaDAO().listar_id(id)

    @staticmethod
    def atualizar_venda(id, data, carrinho, total, id_cliente):
        atual = Service.listar_vendas_por_id(id)
        situacao = atual.get_situacao() if atual is not None else "Pedido realizado"
        id_entregador = (
            atual.get_id_entregador() if atual is not None else None
        )
        v = Venda(
            id, data, carrinho, total, id_cliente, situacao, id_entregador
        )
        VendaDAO().atualizar(v)

    @staticmethod
    def excluir_venda(id):
        VendaDAO().excluir(id)

    @staticmethod
    def distribuir_entrega(id_venda, id_entregador):
        venda = Service.listar_vendas_por_id(id_venda)
        if venda is None:
            raise ValueError("Pedido não encontrado.")
        entregador = Service.listar_clientes(id_entregador)
        if entregador is None or entregador.get_tipo() != "entregador":
            raise ValueError("Entregador não encontrado.")
        if venda.get_situacao() != "Pedido realizado":
            raise ValueError("Somente pedidos realizados podem ser distribuídos.")
        venda.set_id_entregador(id_entregador)
        venda.set_situacao("Pedido enviado")
        VendaDAO().atualizar(venda)

    @staticmethod
    def listar_entregas_entregador(id_entregador):
        return [
            venda for venda in Service.listar_vendas()
            if venda.get_id_entregador() == id_entregador
        ]

    @staticmethod
    def confirmar_entrega(id_venda, id_entregador):
        venda = Service.listar_vendas_por_id(id_venda)
        if venda is None:
            raise ValueError("Pedido não encontrado.")
        if venda.get_id_entregador() != id_entregador:
            raise ValueError("Este pedido não está atribuído a você.")
        if venda.get_situacao() != "Pedido enviado":
            raise ValueError("Somente pedidos enviados podem ser confirmados.")
        venda.set_situacao("Pedido entregue")
        VendaDAO().atualizar(venda)

#coisas dos produtos

    @staticmethod
    def inserir_produto(
        nome, preco, quantidade, id_categoria, imagem=None, imagem_mime=None
    ):
        descricao_normalizada = Service._texto_normalizado(nome)
        if any(
            Service._texto_normalizado(produto.get_descricao()) == descricao_normalizada
            for produto in Service.listar_produtos()
        ):
            raise ValueError("Já existe um produto cadastrado com esta descrição.")
        dao = ProdutoDAO()
        id_produto = max((p.get_id() for p in dao.listar()), default=0) + 1
        p = Produtos(
            id_produto, nome, preco, quantidade, id_categoria, imagem, imagem_mime
        )
        dao.inserir(p)

    @staticmethod
    def listar_produtos():
        return ProdutoDAO().listar()

    @staticmethod
    def atualizar_produto(
        id, nome, preco, quantidade, id_categoria,
        imagem=None, imagem_mime=None
    ):
        descricao_normalizada = Service._texto_normalizado(nome)
        if any(
            produto.get_id() != id
            and Service._texto_normalizado(produto.get_descricao()) == descricao_normalizada
            for produto in Service.listar_produtos()
        ):
            raise ValueError("Já existe um produto cadastrado com esta descrição.")
        atual = ProdutoDAO().listar_id(id)
        if imagem is None and atual is not None:
            imagem = atual.get_imagem()
            imagem_mime = atual.get_imagem_mime()
        p = Produtos(id, nome, preco, quantidade, id_categoria, imagem, imagem_mime)
        ProdutoDAO().atualizar(p)

    @staticmethod
    def excluir_produto(id):
        carrinhos = list(Service._carrinhos_por_cliente.values())
        if any(
            id in carrinho
            for carrinho in carrinhos
        ):
            raise ValueError("Não é possível excluir um produto incluído em carrinho.")
        for venda in Service.listar_vendas():
            carrinho = venda.get_carrinho()
            if isinstance(carrinho, list):
                if any(
                    item.get("id_produto") == id
                    if isinstance(item, dict)
                    else getattr(item, "get_id_produto", lambda: None)() == id
                    for item in carrinho
                ):
                    raise ValueError("Não é possível excluir um produto vendido.")
        ProdutoDAO().excluir(id)

#coisas das categorias

    @staticmethod
    def inserir_categoria(nome, descricao):
        descricao_normalizada = Service._texto_normalizado(descricao)
        if any(
            Service._texto_normalizado(categoria.get_descricao()) == descricao_normalizada
            for categoria in Service.listar_categorias()
        ):
            raise ValueError("Já existe uma categoria cadastrada com esta descrição.")
        categorias = Service.listar_categorias()
        id_categoria = max((categoria.get_id() for categoria in categorias), default=0) + 1
        c = Categoria(nome, id_categoria, descricao)
        CategoriaDAO().inserir(c)

    @staticmethod
    def listar_categorias():
        return CategoriaDAO().listar()

    @staticmethod
    def atualizar_categoria(id, nome, descricao):
        descricao_normalizada = Service._texto_normalizado(descricao)
        if any(
            categoria.get_id() != id
            and Service._texto_normalizado(categoria.get_descricao()) == descricao_normalizada
            for categoria in Service.listar_categorias()
        ):
            raise ValueError("Já existe uma categoria cadastrada com esta descrição.")
        c = Categoria(nome, id, descricao)
        CategoriaDAO().atualizar(c)

    @staticmethod
    def excluir_categoria(id):
        if any(produto.get_id_categoria() == id for produto in Service.listar_produtos()):
            raise ValueError("Não é possível excluir uma categoria com produtos cadastrados.")
        CategoriaDAO().excluir(id)

#Adm/Usuario

    @staticmethod
    def cliente_criar_admin():
        for c in Service.listar_clientes():
            if c.get_email() == "admin":
                return
        Service.inserir_cliente("admin", "admin", "fone", "1234", "admin")

    @staticmethod
    def cliente_autenticar(email, senha):
        for c in Service.listar_clientes():
            if c.get_email() == email and c.verificar_senha(senha):
                tipo = "admin" if c.get_email() == "admin" else c.get_tipo()
                return {"id": c.get_id(), "nome": c.get_nome(), "tipo": tipo}
        return None

    @staticmethod
    def listar_entregadores():
        return [
            cliente for cliente in Service.listar_clientes()
            if cliente.get_tipo() == "entregador"
        ]

    @staticmethod
    def atualizar_entregador(id, nome, email, fone, senha=None):
        entregador = Service.listar_clientes(id)
        if entregador is None or entregador.get_tipo() != "entregador":
            raise ValueError("Entregador não encontrado.")
        Service.atualizar_cliente(id, nome, email, fone, senha)

    @staticmethod
    def excluir_entregador(id):
        entregador = Service.listar_clientes(id)
        if entregador is None or entregador.get_tipo() != "entregador":
            raise ValueError("Entregador não encontrado.")
        if any(
            venda.get_id_entregador() == id for venda in Service.listar_vendas()
        ):
            raise ValueError("Não é possível excluir um entregador associado a pedidos.")
        ClienteDAO().excluir(id)

    