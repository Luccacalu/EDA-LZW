# Constantes e cabeçalho do arquivo comprimido (números em big-endian). Veja:
#   bytes 0~3   magic number "LZW1"
#   byte  4    largura dos códigos em bits (12)
#   byte  5      estratégia de dicionário cheio (1 = reset)
#   bytes 6~13  tamanho do arquivo original
#   bytes 14~  códigos de 12 bits, MSB first, último byte preenchido com zeros

MAGIC = b"LZW1"
LARGURA_CODIGO = 12
TAMANHO_DICIONARIO = 1 << LARGURA_CODIGO # 4096 entradas, códigos 0~4095
NUM_RAIZES = 256 # códigos 0~255 são os próprios bytes

ESTRATEGIA_RESET = 1

TAMANHO_CABECALHO = len(MAGIC) + 1 + 1 + 8





class ArquivoMalformado(Exception):
    pass


def montar_cabecalho(tamanho_original):
    return (
        MAGIC
        + bytes([LARGURA_CODIGO, ESTRATEGIA_RESET])
        + tamanho_original.to_bytes(8, "big")
    )


# valida o cabeçalho e devolve (tamanho_original, bytes_dos_codigos)
def ler_cabecalho(conteudo):
    if len(conteudo) < TAMANHO_CABECALHO:
        raise ArquivoMalformado("arquivo menor que o cabeçalho (não é um arquivo LZW)")
    if conteudo[0:4] != MAGIC:
        raise ArquivoMalformado("magic number inválido (não é um arquivo LZW)")
    if conteudo[4] != LARGURA_CODIGO:
        raise ArquivoMalformado(
            "largura de código não suportada: %d (esperado %d)" % (conteudo[4], LARGURA_CODIGO)
        )
    if conteudo[5] != ESTRATEGIA_RESET:
        raise ArquivoMalformado("estratégia de dicionário cheio não suportada: %d" % conteudo[5])

    tamanho_original = int.from_bytes(conteudo[6:TAMANHO_CABECALHO], "big")
    return tamanho_original, conteudo[TAMANHO_CABECALHO:]
