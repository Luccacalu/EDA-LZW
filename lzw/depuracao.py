# Modo --debug: imprime na saída padrão o rastro passo a passo. Apenas usado quando --debug está ligado e é feito para arquivos pequenos.

from lzw.formato import NUM_RAIZES, TAMANHO_DICIONARIO


# byte imprimível vira o próprio caractere, o resto vira \xNN
def mostrar_byte(valor):
    if 32 <= valor < 127 and valor != 92: # 92 é a barra invertida
        return chr(valor)
    return "\\x%02x" % valor


def mostrar_texto(dados):
    return "".join(mostrar_byte(b) for b in dados)


# por exemplo: 256 = (65, 'B') "AB"  ->  índice = (código do prefixo, byte sufixo) "string"
def descrever_entrada(indice, prefixo, sufixo, texto):
    return '%d = (%d, \'%s\') "%s"' % (indice, prefixo, mostrar_byte(sufixo), mostrar_texto(texto))


# monta uma linha da tabela - a última coluna não tem largura fixa
def _linha(larguras, passo, coluna_a, coluna_b, coluna_c):
    return "%-*s %-*s %-*s %s" % (
        larguras[0], passo, larguras[1], coluna_a, larguras[2], coluna_b, coluna_c
    )


LARGURAS_COMPRESSAO = (6, 14, 6) # passo, string, emite
LARGURAS_DESCOMPRESSAO = (6, 6, 14) # passo, lido, string


# colunas: passo, string, emite, nova entrada
class RastroCompressao:
    def __init__(self):
        self.passo = 0
        self.textos = {} # texto de cada código novo (>= 256), só para mostrar
        print(_linha(LARGURAS_COMPRESSAO, "passo", "string", "emite", "nova entrada"))

    def _texto(self, codigo):
        if codigo < NUM_RAIZES:
            return bytes([codigo])
        return self.textos[codigo]

    # um código foi emitido e a entrada indice_novo = (codigo, byte_sufixo) foi criada
    def emitiu(self, codigo, indice_novo, byte_sufixo):
        self.passo += 1
        texto = self._texto(codigo)
        novo_texto = texto + bytes([byte_sufixo])
        self.textos[indice_novo] = novo_texto
        print(_linha(
            LARGURAS_COMPRESSAO,
            self.passo,
            '"%s"' % mostrar_texto(texto),
            codigo,
            descrever_entrada(indice_novo, codigo, byte_sufixo, novo_texto),
        ))

    # último código, não cria entrada
    def ultimo(self, codigo):
        self.passo += 1
        print(_linha(LARGURAS_COMPRESSAO, self.passo,
                    '"%s"' % mostrar_texto(self._texto(codigo)), codigo, "-"))

    def reset(self):
        self.textos = {}
        print("       >> dicionário cheio (%d entradas): RESET, restam só as raízes 0..%d"
            % (TAMANHO_DICIONARIO, NUM_RAIZES - 1))


# colunas: passo, lido, string, nova entrada
class RastroDescompressao:
    def __init__(self):
        self.passo = 0
        print(_linha(LARGURAS_DESCOMPRESSAO, "passo", "lido", "string", "nova entrada"))

    # nova_entrada é (indice, prefixo, sufixo, texto_novo) ou None (primeiro código não cria entrada)
    # especial marca o caso KwKwK
    def leu(self, codigo, texto, nova_entrada=None, especial=False):
        self.passo += 1
        if nova_entrada is None:
            nova = "-"
        else:
            nova = descrever_entrada(*nova_entrada)
        if especial:
            nova += "   [caso KwKwK: código ainda não estava no dicionário]"
        print(_linha(LARGURAS_DESCOMPRESSAO, self.passo, codigo, '"%s"' % mostrar_texto(texto), nova))

    def reset(self):
        print("       >> dicionário cheio (%d entradas): RESET, restam só as raízes 0..%d"
            % (TAMANHO_DICIONARIO, NUM_RAIZES - 1))
