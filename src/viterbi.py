import numpy as np


def initialise(log_pi, log_emit_1):
    return log_pi + log_emit_1


def recursion_step(V_prev, log_A, log_emit_i):
    scores = V_prev[:, None] + log_A
    bp = np.argmax(scores, axis=0)
    V_i = scores[bp, np.arange(len(bp))] + log_emit_i
    return V_i, bp


def terminate(V_last):
    best = int(np.argmax(V_last))
    return best, float(V_last[best])


def backtrack(BP, last_tag):
    n = BP.shape[0]
    path = [last_tag]
    for i in range(n - 1, 0, -1):
        path.append(int(BP[i, path[-1]]))
    return path[::-1]


def viterbi(log_pi, log_A, log_emit):
    n, T = log_emit.shape
    V = np.full((n, T), -np.inf)
    BP = np.zeros((n, T), dtype=int)
    V[0] = initialise(log_pi, log_emit[0])
    for i in range(1, n):
        V[i], BP[i] = recursion_step(V[i - 1], log_A, log_emit[i])
    last, score = terminate(V[-1])
    return backtrack(BP, last), score, V, BP
