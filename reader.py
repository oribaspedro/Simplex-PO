import re
import numpy as np

def normalizar(expressao):
    # Substitui traço longo (U+2212) e outros traços Unicode por hífen ASCII
    expressao = expressao.replace('\u2212', '-').replace('\u2013', '-').replace('\u2014', '-')
 
    # remove espaço entre sinal e termo
    expressao = re.sub(r'([+-])\s+', r'\1', expressao)
 
    return expressao

def parse_termos(expressao, n_vars):

    vetor = np.zeros(n_vars)
    
    expressao = normalizar(expressao)

    termos = re.findall(r'[+-]?\s*\d*\.?\d*x\d+', expressao)

    for termo in termos:

        termo = termo.replace(" ", "")

        coef, var = termo.split('x')

        # trata coeficientes implícitos
        if coef in ['', '+']:
            coef = 1
        elif coef == '-':
            coef = -1
        else:
            coef = float(coef)

        indice = int(var) - 1
        vetor[indice] = coef

    return vetor


def reader(nome_arquivo="entrada.txt"):

    # separando as linhas da entrada
    with open(nome_arquivo) as f:
        linhas = [l.strip() for l in f.readlines() if l.strip()]

    print('\n\n',linhas,'\n\n')

    # identificando o x de maior grau
    max_var = 0
    for linha in linhas:
        xs = re.findall(r'x(\d+)', linha)
        if xs:
            max_var = max(max_var, max(map(int, xs)))
    n = max_var

    # funcao principal
    func = linhas[0].split('=')[1]
    c = parse_termos(func, n)
    if "max" in linhas[0].lower():
        c = c * (-1)

    # matriz com as funcoes de restricao, excluindo a primeira e a ultima linhas (funcao z e nao negatividade)
    restricoes = linhas[1:-1]

    A = []
    b = []
    sinais = []

    for r in restricoes:
        # pega a parte da esquerda, a funcao da restricao
        esquerda, resto = re.split(r'(<=|>=|=|<|>)', r)[0:2]

        # guarda o sinal pra adicionar variavel de folga depois
        sinal = re.search(r'(<=|>=|=|<|>)', r).group()

        # pega o valor apos o sinal
        direita = r.split(sinal)[1]
        if ">" in sinal:
            A.append(-parse_termos(esquerda, n))
            b.append(-float(direita))
        else:
            A.append(parse_termos(esquerda, n))
            b.append(float(direita))
        sinais.append(sinal)

    A = np.array(A)
    b = np.array(b)

    return c, A, b, sinais

def formatarEntrada():

    c, A, b, sinais = reader()

    m, n = A.shape

    colunasFolga = []

    for i in range(m):

        colunaFolga = np.zeros(m)

        if '<' in sinais[i]:
            colunaFolga[i] = 1.0

        elif '>' in sinais[i]:
            colunaFolga[i] = -1.0

        colunasFolga.append(colunaFolga)

    # transforma lista em matriz
    F = np.array(colunasFolga).T
    
    # adiciona colunas de folga
    A = np.column_stack((A, F))

    # custo das folgas = 0
    c = np.concatenate((c, np.zeros(len(F[0]))))

    return c, A, b

    
'''c, A, b = formatarEntrada()
print(A)
print(c)
print(b)'''