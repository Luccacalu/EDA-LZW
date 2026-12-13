# Compressão LZW
# -> Mantém a maior string 'w' que já está no dicionário. Quando w + próximo byte não existe: emite o código de w, cadastra w + byte e recomeça com w = byte.
# O dicionário é uma tabela hash com chave (código do prefixo, byte sufixo), então cada passo é O(1). Os códigos 0~255 são os próprios bytes e não ficam na tabela.

from lzw.bits import EscritorDeBits
from lzw.formato import (
    LARGURA_CODIGO,
    NUM_RAIZES,
    TAMANHO_DICIONARIO,
    montar_cabecalho,
)



# retornar o conteúdo completo do arquivo comprimido (rastro é só do --debug)
def comprimir(dados, rastro=None):
    escritor = EscritorDeBits()

    if len(dados) > 0:
        dicionario = {} # (código do prefixo, byte) -> código da string nova
        proximo_codigo = NUM_RAIZES

        entrada = iter(dados)
        codigo = next(entrada) # código da string atual, começa com o primeiro byte

        for byte in entrada:
            chave = (codigo, byte)
            if chave in dicionario:
                codigo = dicionario[chave]
                continue

            # string + byte é nova: emite a string e cadastra a nova
            escritor.escrever(codigo, LARGURA_CODIGO)
            dicionario[chave] = proximo_codigo
            if rastro:
                rastro.emitiu(codigo, proximo_codigo, byte)
            proximo_codigo += 1

            # dicionário cheio: reset, o descompressor faz o mesmo neste ponto
            if proximo_codigo == TAMANHO_DICIONARIO:
                dicionario.clear()
                proximo_codigo = NUM_RAIZES
                if rastro:
                    rastro.reset()

            codigo = byte

        # fim da entrada - emite a última string
        escritor.escrever(codigo, LARGURA_CODIGO)
        if rastro:
            rastro.ultimo(codigo)

    return montar_cabecalho(len(dados)) + escritor.finalizar()
