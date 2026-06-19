import re
import numpy as np
from utils import multMatrizes, inversa, sorteioIndicesBasica
from reader import reader, adicionarVariaveisFolga, adicionarVariaveisArtificiais


c, A, b, sinais = reader()
c, A, b, indicesFolga = adicionarVariaveisFolga(c, A, b, sinais)
b = b.reshape(-1,1)
m, n = A.shape
fxObj = 0


print("A: ", A)
print("b: ", b)

print("M: ", m)
print("N: ", n)
print("A: ", A)


def fase1(c: np.ndarray, A: np.ndarray, B: np.ndarray, NB: np.ndarray, b: np.ndarray, indices_B, indices_NB, fxObj):
    print("DENTRO DA FASE 1\n")
    while(True):
        cB = c[indices_B]
        cNB = c[indices_NB]
        print("B na fase 1:\n", B)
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
        print("xB na funcao:\n", xB)
        k = list(custosRelativos).index(np.min(custosRelativos))
        print("K: ", k)
        print("custos relativos: ", custosRelativos)

        # passo 3
        if(custosRelativos[k] >= 0):
            if(any(item in indicesArtificiais for item in indices_B)):
                raise Exception("PROBLEMA INFACTIVEL");
            else:
                return indices_B
        else:
            y = multMatrizes(Binv, NB[:, k].reshape(-1, 1))
            # passo 5
            print("Y ANTES DA VERIFICACAO DE PROBLEMA ILIMITADO:\n", y)
            if(np.all(y <= 1e-8)):
                raise Exception("PROBLEMA ILIMITADO!")
            
            epsilon = np.inf
            idx_sai = -1
            for i in range(m):
                if y[i][0] > 1e-8:  # só considera y > 0
                    razao = xB[i][0] / y[i][0]
                    if razao < epsilon:
                        epsilon = razao
                        idx_sai = i

            # passo 6
            # atualiza base: coluna k de NB entra, coluna idx_sai de B sai
            entra = indices_NB[k]
            sai = indices_B[idx_sai]
        
            indices_B[idx_sai] = entra
            indices_NB[k] = sai
        
            B  = A[:, indices_B]
            NB = A[:, indices_NB]


def fase2(c: np.ndarray, A: np.ndarray, B: np.ndarray, NB: np.ndarray, b: np.ndarray, indices_B, indices_NB, fxObj):
    print("DENTRO DA FASE 2\n")
    m, n = A.shape
    while (True):
        print("BASICA B:\n", B)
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
        print("xB na funcao:\n", xB)
        k = list(custosRelativos).index(np.min(custosRelativos))
        print("K: ", k)
        print("custos relativos: ", custosRelativos)
        # passo 3
        if(custosRelativos[k] >= 0):
            break
        else:
            print("NB: ", NB)
            print("NB[: k]: ", NB[:, k].reshape(-1, 1))
            
            # passo 4
            y = multMatrizes(Binv, NB[:, k].reshape(-1, 1))

            # passo 5
            print("Y ANTES DA VERIFICACAO DE PROBLEMA ILIMITADO:\n", y)
            if(np.all(y <= 1e-8)):
                raise Exception("PROBLEMA ILIMITADO!")
            
            epsilon = np.inf
            idx_sai = -1
            for i in range(m):
                if y[i][0] > 1e-8:  # só considera y > 0
                    razao = xB[i][0] / y[i][0]
                    if razao < epsilon:
                        epsilon = razao
                        idx_sai = i
        

            # passo 6
            # atualiza base: coluna k de NB entra, coluna idx_sai de B sai
            entra = indices_NB[k]
            sai = indices_B[idx_sai]
        
            indices_B[idx_sai] = entra
            indices_NB[k] = sai
        
            B  = A[:, indices_B]
            NB = A[:, indices_NB]
    
    return fxObj, xB

print("SINAIS:\n", sinais)
contagemMaiorIgual = sinais.count(">")
contagemMaiorIgual += sinais.count("=")
contagemMaiorIgual += sinais.count(">=")
print("contMaiorIgual: ", contagemMaiorIgual)

#fase 2 direto
if contagemMaiorIgual == 0:
    indices_B = sorteioIndicesBasica(A, b)
    indices_NB = []
    for i in range(n):
        if(i not in indices_B):
            indices_NB.append(i)
    B = A[:, indices_B]
    NB = A[:, indices_NB]
    fxObj, xB = fase2(c, A, B, NB, b, indices_B, indices_NB, fxObj)
#fase 1
else:
    A_fase1, b_fase1, indices_B_fase1, indicesArtificiais = adicionarVariaveisArtificiais(A, b, sinais, contagemMaiorIgual, indicesFolga)
    print("INDICES ARTIFICIAIS:\n", indicesArtificiais)
    m, n = A_fase1.shape
    indices_NB_fase1 = []
    for i in range(n):
        if(i not in indices_B_fase1):
            indices_NB_fase1.append(i)
    B_fase1 = A_fase1[:, indices_B_fase1]
    NB_fase1 = A_fase1[:, indices_NB_fase1]
    c_fase1 = np.zeros(n)
    for idx in indicesArtificiais:
        c_fase1[idx] = 1.0
    print("C FASE 1:\n", c_fase1)
    indices_B = fase1(c_fase1, A_fase1, B_fase1, NB_fase1, b_fase1, indices_B_fase1, indices_NB_fase1, fxObj)
    m, n = A.shape
    indices_NB = []
    for i in range(n):
        if(i not in indices_B_fase1):
            indices_NB.append(i)
    B = A[:, indices_B]
    NB = A[:, indices_NB]
    fxObj, xB = fase2(c, A, B, NB, b, indices_B, indices_NB, fxObj)

print("SOLUÇÃO ÓTIMA:")
print("Valor ótimo f(x):", fxObj)
print(indices_B)
print(xB)

for i in range(len(xB)):
    print("x", indices_B[i]+1, "=", xB[i])