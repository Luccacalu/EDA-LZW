# Descompressão LZW
# O dicionário é um vetor de strings indexado pelo código (acesso O(1))
# -> Ele é montado um passo atrás do compressor: ao ler cada código (menos o primeiro), cadastra string do código anterior + primeiro byte da string atual.
# Caso KwKwK (AAAA, por exemplo): o código lido pode ser o da entrada que ainda está sendo criada. Aí a string é a anterior + o primeirs byte dela mesma.

from lzw.bits import LeitorDeBits

from lzw.formato import (
    LARGURA_CODIGO,
    NUM_RAIZES,
    TAMANHO_DICIONARIO,
    ArquivoMalformado,
    ler_cabecalho,
)



# devolve os bytes originais - levanta ArquivoMalformado se o arquivo for inválido
def descomprimir(conteudo, rastro=None):
    tamanho_original, bytes_dos_codigos = ler_cabecalho(conteudo)
    leitor = LeitorDeBits(bytes_dos_codigos)

    textos = [bytes([b]) for b in range(NUM_RAIZES)]
    saida = bytearray()
    texto_anterior = None
    codigo_anterior = None

    while True:
        codigo = leitor.ler(LARGURA_CODIGO)
        if codigo is None:
            break

        nova_entrada = None # só para o rastro
        especial = False

        if texto_anterior is None:
            # primeiro código, tem que ser um byte
            if codigo >= NUM_RAIZES:
                raise ArquivoMalformado("primeiro código inválido: %d" % codigo)
            texto = textos[codigo]
        else:
            if codigo < len(textos):
                texto = textos[codigo]
            elif codigo == len(textos):
                # caso KwKwK
                texto = texto_anterior + texto_anterior[:1]
                especial = True
            else:
                raise ArquivoMalformado("código %d não existe no dicionário" % codigo)

            # cadastra (código anterior, primeiro byte da string atual)
            indice_novo = len(textos)
            textos.append(texto_anterior + texto[:1])
            nova_entrada = (indice_novo, codigo_anterior, texto[0], textos[indice_novo])

        saida += texto
        if len(saida) > tamanho_original:
            raise ArquivoMalformado("dados descomprimidos excedem o tamanho original do cabeçalho")

        if rastro:
            rastro.leu(codigo, texto, nova_entrada, especial)

        # dicionário cheio, mesmo reset do compressor
        if len(textos) == TAMANHO_DICIONARIO:
            del textos[NUM_RAIZES:]
            if rastro:
                rastro.reset()

        texto_anterior = texto
        codigo_anterior = codigo


    if not leitor.preenchimento_valido():
        raise ArquivoMalformado("bits sobrando no fim do arquivo (arquivo truncado ou corrompido)")
    if len(saida) != tamanho_original:
        raise ArquivoMalformado(
            "tamanho descomprimido (%d) diferente do cabeçalho (%d): arquivo truncado ou corrompido"
            % (len(saida), tamanho_original)
        )

    return bytes(saida)
