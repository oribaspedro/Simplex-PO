import re
import numpy as np
from utils import detLaplace, multMatrizes, inversa, tratarZerosNegativos
from reader import formatarEntrada
import random

c, A, b = formatarEntrada()
b = b.reshape(-1,1)
m, n = A.shape

print("M: ", m)
print("N: ", n)
print("A: ", A)

while True:

    # sorteia índices de colunas
    indices_B = random.sample(range(n), m)

    # monta matriz básica
    B = A[:, indices_B]

    # se nao for invertivel, vai pra proxima iteracao
    if abs(detLaplace(B)) < 1e-8:
        continue

    # verifica se a base escolhida além de invertivel, é viavel (xB nao pode ter valores negativos), se for quebra o loop
    xB_inicial = multMatrizes(inversa(B), b)
    if np.all(xB_inicial >= -1e-8):
        break

#indices_B = [2, 3, 4]
B = A[:, indices_B]
indices_NB = []
for i in range(n):
    if(i not in indices_B):
        indices_NB.append(i)

NB = A[:, indices_NB]

while (True):
    cB = c[indices_B]
    cNB = c[indices_NB]
    Binv = inversa(B)

    # passo 1
    xB = multMatrizes(Binv, b)
    xN = np.zeros((n-m, 1))
    fxObj = 0
    
    for i in range (len(indices_B)):
        fxObj = fxObj + (c[indices_B[i]] * xB[i][0])
    
    # passo 2
    # 2.1
    multSimplex = multMatrizes(cB.reshape(1, -1), Binv)

    # 2.2
    custosRelativos = np.zeros((n-m, 1))
    for i in range(n-m):
        custosRelativos[i] = c[indices_NB[i]] - multMatrizes(multSimplex, NB[:, i].reshape(-1, 1))

    # 2.3
    k = list(custosRelativos).index(np.min(custosRelativos))
    print("K: ", k)

    # passo 3
    if(custosRelativos[k] >= 0):
        break
    else:
        print("NB: ", NB)
        print("NB[: k]: ", NB[:, k].reshape(-1, 1))
        
        # passo 4
        y = multMatrizes(Binv, NB[:, k].reshape(-1, 1))
        epsilon = np.inf
        idx_sai = -1
        for i in range(m):
            if y[i][0] > 1e-8:  # só considera y > 0
                razao = xB[i][0] / y[i][0]
                if razao < epsilon:
                    epsilon = razao
                    idx_sai = i
    
        # se nenhum y > 0, problema tem solucao otima ilimitada
        if idx_sai == -1:
            print("Problema ilimitado!")
            break
    
        # atualiza base: coluna k de NB entra, coluna idx_sai de B sai
        entra = indices_NB[k]
        sai = indices_B[idx_sai]
    
        indices_B[idx_sai] = entra
        indices_NB[k] = sai
    
        B  = A[:, indices_B]
        NB = A[:, indices_NB]
        

print("SOLUÇÃO ÓTIMA:")
print("Valor ótimo f(x):", fxObj)
 
xB_final = multMatrizes(inversa(B), b)
x = np.zeros(n)
for i in range(m):
    x[indices_B[i]] = xB_final[i][0]
 
for i in range(n):
    print("x", i+1, "=", round(x[i], 6))