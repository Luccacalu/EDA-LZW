# Compressão de dados pelo método LZW

Trabalho de MATA54 (Estruturas de Dados e Algoritmos II): compressor e descompressor de arquivos baseados no algoritmo LZW, em Python 3.12, sem nenhuma lib de compressão.

[Link do Repositório](https://github.com/Luccacalu/EDA-LZW.git)

## Autor - Componente

Lucca Giovanni Lobo Gonçalves - Luccacalu - 222215082

## Instruções de compilação e execução

O `make` apenas marca o `lzw_tool` como executável:

```sh
make
```

Comando:

```sh
./lzw_tool [--debug] <MODO> <arquivo_entrada> <arquivo_saida>
```
Modo:

- `--com`  : comprime `arquivo_entrada` e grava em `arquivo_saida`
- `--desc` : descomprime `arquivo_entrada` e restaura os dados em `arquivo_saida`

----------

`--debug` é opcional, deve ser escrito antes do modo e imprime na saída padrão o rastro passo a passo

Exemplos:

```sh
./lzw_tool --com dados.txt dados.lzw
./lzw_tool --desc dados.lzw dados_restaurado.txt
./lzw_tool --debug --com teste.txt teste.lzw
./lzw_tool --debug --desc teste.lzw teste_restaurado.txt
cmp dados.txt dados_restaurado.txt && echo igual
```

Parâmetros inválidos, arquivo de entrada ilegível, arquivo comprimido malformado ou saída não gravável: mensagem em **stderr** e código de saída diferente de zero (`2` para parâmetros inválidos, `1` para os outros erros). Se der o erro, o arquivo de saída não é criado.

O Makefile tem também o alvo `make clean`, que remove os `__pycache__`.

## Versão implementada

**Largura fixa de 12 bits** (versão básica): todo código ocupa exatamente 12 bits, então o dicionário tem 4096 entradas (códigos 0 a 4095). Os códigos 0-255 são os próprios bytes (raízes). Os códigos 256-4095 são aprendidos durante a compressão.

## Organização do código

`lzw_tool`: linha de comando: lê parâmetros, lê/grava arquivos, trata erros        
`lzw/compressor.py`: algoritmo de compressão                                                
`lzw/descompressor.py`: algoritmo de descompressão (inclui o caso KwKwK)                       
`lzw/bits.py`: `EscritorDeBits` / `LeitorDeBits`: empacotam códigos de 12 bits em bytes 
`lzw/formato.py`: constantes, montagem e validação do cabeçalho                          
`lzw/depuracao.py`: rastro do modo `--debug`

## Estruturas de dados

**Compressão - tabela hash (dict do Python) com chave `(código do prefixo, byte sufixo)`.**
A cada byte lido, o compressor pergunta se o par `(código da string atual, byte)` já existe. A chave é o par, e não a string completa, então a busca custa O(1) esperado, qualquer que seja o comprimento da string que o código representa. A string atual nunca é montada, pois ela é apenas o seu código. Os 256 bytes não ficam na tabela, o código de uma string de um byte é o próprio byte.

**Descompressão - vetor (list) de strings indexado pelo código.** 
Como os códigos são gerados em sequência (256, 257, 258, ...), o código lido é o índice do vetor e o acesso é O(1), sem busca. O descompressor cria as entradas um passo atrás do compressor: ao ler cada código (menos o primeiro) cadastra `string do código anterior + primeiro byte da string atual`.

**Caso especial KwKwK** (ex.: `AAAA`, `ABABABA`) 
O código lido pode ser exatamente o da entrada que ainda está sendo criada, assim ainda não está no vetor. Nesse caso a string só pode ser `string anterior + primeiro byte da string anterior`, e o descompressor trata isso explicitamente (em `--debug` a linha é marcada com `[caso KwKwK ...]`).

## Estratégia de dicionário cheio: reset

Quando a entrada de código 4095 é cadastrada, o dicionário está cheio e é **reiniciado**: ficam apenas as 256 raízes e o aprendizado recomeça em 256. Nenhum código especial é transmitido, assim o compressor e descompressor aplicam a regra no mesmo ponto.

- Compressor: logo depois de cadastrar a entrada 4095 (ou seja, após emitir o 3840º código desde o último reset), limpa a tabela hash e volta ao próximo código livre para 256.
- Descompressor: como cadastra um passo atrás, a entrada 4095 só é criada ao ler o código seguinte (o 3841). Logo depois de criá-la (vetor com 4096 posições), apaga as posições 256 a 4095. O código anterior é mantido após o reset, então o código seguinte cria a entrada 256. O código lido nesse passo é sempre uma raiz (o compressor acabou de reiniciar), então a decodificação não depende do reset.

## Formato do arquivo comprimido

Cabeçalho de 14 bytes (números em big-endian), seguido dos códigos:

0-3: magic number `LZW1` (`4C 5A 57 31`)
4: largura dos códigos em bits: `12`
5: estratégia de dicionário cheio: `1` = reset
6-13: tamanho do arquivo original em bytes (inteiro de 64 bits)
14-fim: sequência de códigos de 12 bits

**Ordem dos bits: MSB first** 
Cada código é escrito do bit mais significativo para o menos significativo, e o primeiro bit escrito vai para o bit mais significativo do byte. Dois códigos de 12 bits ocupam exatamente 3 bytes: `0xABC` e `0xDEF` viram `AB CD EF`. O empacotamento usa deslocamentos (`<<`, `>>`) e máscaras (`&`, `|`) em `lzw/bits.py`.

**Término** 
O último byte é completado com bits `0` (preenchimento). Como 12 bits formam um código e o preenchimento tem no máximo 4 bits, ele nunca forma um código e é descartado. O tamanho original no cabeçalho permite ao descompressor conferir que o arquivo não foi truncado nem corrompido. Arquivo vazio -> só o cabeçalho (14 bytes).

Exemplo, entrada `ABABABA` (7 bytes) -> códigos `65 66 256 258`:

```
4C 5A 57 31  0C  01  00 00 00 00 00 00 00 07  04 10 42 10 01 02
 magic       12  reset      tamanho = 7         0x041 0x042 0x100 0x102
```

O descompressor rejeita (erro + código != 0) arquivos com: *magic* errado, cabeçalho incompleto, largura/estratégia não suportadas, primeiro código que não é byte, código inexistente no dicionário, bits de preenchimento inválidos ou tamanho descomprimido diferente do cabeçalho.

## Modo `--debug`

Executa normalmente (o arquivo de saída é idêntico ao do modo sem `--debug`) e imprime o rastro.

Compressão de `ABABABA` (`string` = string emitida, `emite` = seu código):

```
passo  string         emite  nova entrada
1      "A"            65     256 = (65, 'B') "AB"
2      "B"            66     257 = (66, 'A') "BA"
3      "AB"           256    258 = (256, 'A') "ABA"
4      "ABA"          258    -
```

Descompressão do mesmo arquivo (`lido` = código lido):

```
passo  lido   string         nova entrada
1      65     "A"            -
2      66     "B"            256 = (65, 'B') "AB"
3      256    "AB"           257 = (66, 'A') "BA"
4      258    "ABA"          258 = (256, 'A') "ABA"   [caso KwKwK: código ainda não estava no dicionário]
```

Cada nova entrada aparece como `índice = (código do prefixo, 'byte sufixo') "string completa"`. Bytes não imprimíveis aparecem como `\xNN`. Quando o dicionário enche, as duas operações registram `>> dicionário cheio (4096 entradas): RESET, restam só as raízes 0..255`. O modo é pensado para arquivos pequenos.

## Taxas de compressão

Taxa = tamanho comprimido / tamanho original (menor é melhor). Cada arquivo foi comprimido e descomprimido com o `lzw_tool` e voltou idêntico ao original (md5). Os tempos são da atual máquina (Windows 11, Python 3.13) - o limite da especificação é 60s por operação. O texto é sintético (palavras em português aleatórias) e os "bytes aleatórios" fazem o papel de um arquivo já comprimido.

| Categoria        | Arquivo                                               | Original (bytes) | Comprimido (bytes) | Taxa   | Comprimir (s) | Descomprimir (s) |
|------------------|-------------------------------------------------------|-----------------:|-------------------:|-------:|--------------:|-----------------:|
| Com redundância  | texto (1 MB)                                          |        1.000.000 |            385.081 |  0,385 |          0,43 |             0,40 |
| Com redundância  | código-fonte (.py do projeto)                         |           14.063 |              7.574 |  0,539 |          0,05 |             0,05 |
| Com redundância  | imagem BMP 512x512                                    |          786.486 |            131.051 |  0,167 |          0,22 |             0,17 |
| Já comprimido    | bytes aleatórios (1 MB)                               |        1.000.000 |          1.458.253 |  1,458 |          0,78 |             1,02 |
| Borda            | arquivo vazio                                         |                0 |                 14 |    n/a |          0,04 |             0,04 |
| Borda            | arquivo de 1 byte                                     |                1 |                 16 | 16,000 |          0,04 |             0,05 |
| Borda            | byte repetido (1 MB)                                  |        1.000.000 |              2.135 |  0,002 |          0,20 |             0,05 |
| Borda            | grande: texto de 5 MB (dicionário enche várias vezes) |        5.000.000 |          1.924.142 |  0,385 |          1,70 |             1,83 |
| Limite 20 MB     | texto (20 MB)                                         |       20.000.000 |          7.691.957 |  0,385 |          6,45 |             6,34 |
| Limite 20 MB     | bytes aleatórios (20 MB)                              |       20.000.000 |         29.164.274 |  1,458 |         17,86 |            23,24 |

Arquivos reais já comprimidos, testados por fora (também voltaram idênticos, md5):

| Arquivo        | Original (bytes) | Comprimido (bytes) | Taxa  |
|----------------|-----------------:|-------------------:|------:|
| JPG 1920x1200  |          542.091 |            774.170 | 1,428 |
| PDF            |        1.403.935 |          1.847.321 | 1,316 |
| PDF            |          577.799 |            774.749 | 1,341 |

**Comentários**
- Texto, código-fonte e BMP têm muita repetição de sequências, que o dicionário aprende, e caem para 17% a 54% do tamanho. O BMP (cores chapadas) é o que mais comprime. O texto sintético se estabiliza em 0,385, mesmo depois de vários resets, já que o dicionário reaprende com rapidez.

- Dados já comprimidos (JPG, PDF) e aleatórios não têm repetição, quase todo código emitido representa 1 ou 2 bytes,mas custa 12 bits, então o arquivo **cresce** (aprox 1,3 a 1,46x, o teto é aprox 1,5x com 12 bits).

- Um único byte repetido é o melhor caso, as strings crescem uma letra por código e a taxa chega a 0,002.

- Arquivos muito pequenos crescem por causa do cabeçalho de 14 bytes (vazio: 14 bytes | 1 byte: 16).
