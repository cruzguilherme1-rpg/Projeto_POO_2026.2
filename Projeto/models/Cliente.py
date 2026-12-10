import hashlib
import hmac
import secrets


class Cliente:
    def __init__(self, id, nome, email, fone, senha, tipo="cliente"):
        self.set_id(id)
        self.set_nome(nome)
        self.set_email(email)
        self.set_fone(fone)
        self.set_senha(senha)
        self.set_tipo(tipo)

    def __str__(self):
        return f"ID: {self.__id} | Nome: {self.__nome} | E-mail: {self.__email} | Fone: {self.__fone}"
    
    def set_id(self, id): self.__id = id
    def set_nome(self, nome):
        if nome == "": raise ValueError("Nome deve ser informado") 
        self.__nome = nome

    def set_email(self, email):
        if email == "": raise ValueError("E-mail deve ser informado")
        self.__email = email
    def set_fone(self, fone): 
        if fone == "": raise ValueError("fone deve ser informado")
        self.__fone = fone
    def set_senha(self, senha):
        if senha == "": raise ValueError("Senha deve ser informada")
        self.__senha = senha
    def set_tipo(self, tipo):
        if tipo not in ("cliente", "entregador", "admin"):
            raise ValueError("Tipo de usuário inválido.")
        self.__tipo = tipo

    def get_id(self): return self.__id
    def get_nome(self): return self.__nome
    def get_email(self): return self.__email
    def get_fone(self): return self.__fone
    def get_senha(self): return self.__senha
    def get_tipo(self): return self.__tipo

    def verificar_senha(self, senha):
        if not senha:
            return False
        if self.__senha.startswith("pbkdf2_sha256$"):
            partes = self.__senha.split("$", 2)
            if len(partes) != 3:
                return False
            try:
                salt = bytes.fromhex(partes[1])
                hash_armazenado = partes[2]
                hash_informado = hashlib.pbkdf2_hmac(
                    "sha256", senha.encode(), salt, 600000
                ).hex()
            except ValueError:
                return False
            return hmac.compare_digest(hash_informado, hash_armazenado)
        return hmac.compare_digest(self.__senha.encode(), senha.encode())

    def to_json(self):
        senha = self.__senha
        if not senha.startswith("pbkdf2_sha256$"):
            salt = secrets.token_bytes(16)
            hash_senha = hashlib.pbkdf2_hmac(
                "sha256", senha.encode(), salt, 600000
            ).hex()
            senha = f"pbkdf2_sha256${salt.hex()}${hash_senha}"

        clientes = {}
        clientes["id"] = self.__id
        clientes["nome"] = self.__nome
        clientes["email"] = self.__email
        clientes["fone"] = self.__fone
        clientes["senha"] = senha
        clientes["tipo"] = self.__tipo
        return clientes

    @staticmethod
    def from_json(clientes):
        return Cliente(
            clientes["id"],
            clientes["nome"],
            clientes["email"],
            clientes["fone"],
            clientes.get("senha", ""),
            clientes.get("tipo", "cliente"),
        )