import numpy as np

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
    if(detLaplace(A) != 0):
        