import numpy as np
from itertools import permutations
import random
from reader import reader


def detLaplace(A : np.ndarray):
    if(len(A) == 1):
        return A[0][0]
    else:
        if(len(A) == 2):
            return A[0][0] * A[1][1] - A[0][1] * A[1][0]
        else:
            det = 0
            tam = len(A)
            for i in range (tam):
                det += (-1)**(2+i)*A[0][i]*detLaplace(np.delete(np.delete(A, i, axis=1), 0, axis=0))
            return det
        


def inversa(A : np.ndarray):
    A = np.array(A, dtype=float)
    if(detLaplace(A) != 0):
        tam = len(A)
        Ainv = np.eye(tam)

        for i in range (tam):
            pivo = A[i][i]
            j = i + 1
            while(pivo == 0 and j < tam):

                A[[i, j]] = A[[j, i]]
                Ainv[[i, j]] = Ainv[[j, i]]
                
                pivo = A[i][i]
                j = j + 1
            if pivo == 0:
                raise Exception("Nao é possivel encontrar uma inversa para essa matriz")
                
            for j in range (tam):
                if j != i:
                    m = A[j][i] / pivo
                    A[j] = A[j] - m * A[i]
                    Ainv[j] = Ainv[j] - m * Ainv[i]
        for i in range(tam):
            if A[i][i] != 1:
                Ainv[i] = Ainv[i] / A[i][i]
                A[i] = A[i] / A[i][i]
        return Ainv
    else:
        raise Exception("Det(A) = 0, matriz nao tem inversa")
    


def multMatrizes(A : np.ndarray, B : np.ndarray):
    linesA = len(A)
    columnsB = len(B[0])
    columnsA = len(A[0])
    resultado = np.zeros((linesA, columnsB))
    
    for i in range (linesA):
        for j in range (columnsB):
            for k in range (columnsA):
                resultado[i][j] += A[i][k] * B[k][j]
    return resultado



def sorteioIndicesBasica(A: np.ndarray, b: np.ndarray):
    m, n = A.shape
    while True:

        # sorteia índices de colunas
        indices_B = random.sample(range(n), m)

        # monta matriz básica
        B = A[:, indices_B]

        # se nao for invertivel, vai pra proxima iteracao
        if abs(detLaplace(B)) < 1e-8:
            continue

        # verifica se a base escolhida além de invertivel, é viavel (xB nao pode ter valores negativos), se for quebra o loop
        print("B no sorteio:\n", B)
        xB_inicial = multMatrizes(inversa(B), b)
        if np.all(xB_inicial >= -1e-8):
            break
    return indices_B

#a = [[1,2,3],[3,1,-1]]
#b = [[2,2],[1,1],[2,5]]

#print(multMatrizes(a, b))
#print(detLaplace(matriz))
#print(inversa(matriz))