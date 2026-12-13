# Empacota e desempacota códigos de N bits em bytes, MSB first: o bit mais significativo do código é escrito primeiro.
# Exemplo: 0xABC e 0xDEF (12 bits cada) viram os 3 bytes AB CD EF.


class EscritorDeBits:
    def __init__(self):
        self.saida = bytearray() # bytes já completos
        self.acumulador = 0 # bits que ainda não formaram um byte
        self.qtd_bits = 0 # quantos bits há no acumulador

    # escreve os 'largura' bits de 'valor'
    def escrever(self, valor, largura):
        self.acumulador = (self.acumulador << largura) | valor
        self.qtd_bits += largura

        # cada vez que junta 8 bits, tira o byte mais significativo
        while self.qtd_bits >= 8:
            self.qtd_bits -= 8
            self.saida.append((self.acumulador >> self.qtd_bits) & 0xFF)

        # descarta os bits que já viraram byte
        self.acumulador &= (1 << self.qtd_bits) - 1

    # completa o último byte com zeros e devolve tudo
    def finalizar(self):
        if self.qtd_bits > 0:
            self.saida.append((self.acumulador << (8 - self.qtd_bits)) & 0xFF)
            self.acumulador = 0
            self.qtd_bits = 0
        return bytes(self.saida)


class LeitorDeBits:
    def __init__(self, dados):
        self.dados = dados
        self.posicao = 0 # próximo byte a ser lido
        self.acumulador = 0 # bits lidos e ainda não entregues
        self.qtd_bits = 0

    # devolve o próximo código de 'largura' bits, ou None se os bits acabaram
    def ler(self, largura):
        while self.qtd_bits < largura:
            if self.posicao >= len(self.dados):
                return None
            self.acumulador = (self.acumulador << 8) | self.dados[self.posicao]
            self.posicao += 1
            self.qtd_bits += 8

        self.qtd_bits -= largura
        valor = self.acumulador >> self.qtd_bits
        self.acumulador &= (1 << self.qtd_bits) - 1
        return valor

    # depois que 'ler' devolveu None: só pode sobrar menos de 8 bits e todos zero - (é o preenchimento do último byte) - senão o arquivo está truncado ou corrompido
    def preenchimento_valido(self):
        return self.qtd_bits < 8 and self.acumulador == 0
