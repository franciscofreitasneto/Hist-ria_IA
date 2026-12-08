# coding: utf-8
import math
import random


# Conjunto de dados da porta logica XOR (nao linearmente separavel)
DADOS_XOR = [
    ([0.0, 0.0], 0.0),
    ([0.0, 1.0], 1.0),
    ([1.0, 0.0], 1.0),
    ([1.0, 1.0], 0.0),
]


def sigmoide(v):
    """Funcao de ativacao logistica sigmoide (continua e diferenciavel)."""
    return 1.0 / (1.0 + math.exp(-v))


def derivada_sigmoide(y):
    """Derivada da sigmoide em funcao de sua propria saida y = phi(v)."""
    return y * (1.0 - y)


def treinar_perceptron_simples(dados, taxa_aprendizagem=0.1, epocas=50):
    """
    Implementa o Perceptron de camada unica (Rosenblatt, 1958)
    com funcao de ativacao degrau.
    """
    pesos = [0.0, 0.0]
    bias = 0.0

    for _ in range(epocas):
        for entradas, desejado in dados:
            v = pesos[0] * entradas[0] + pesos[1] * entradas[1] + bias
            saida = 1.0 if v >= 0.0 else 0.0
            erro = desejado - saida

            pesos[0] += taxa_aprendizagem * erro * entradas[0]
            pesos[1] += taxa_aprendizagem * erro * entradas[1]
            bias += taxa_aprendizagem * erro

    print("=== 1. PERCEPTRON DE CAMADA UNICA (Regra de Rosenblatt) ===")
    print(f"Apos {epocas} epocas -> Pesos finais: {[round(w, 2) for w in pesos]}, Bias: {round(bias, 2)}")

    acertos = 0
    for entradas, desejado in dados:
        v = pesos[0] * entradas[0] + pesos[1] * entradas[1] + bias
        obtido = 1 if v >= 0.0 else 0
        status = "OK" if obtido == int(desejado) else "ERRO"
        if status == "OK":
            acertos += 1
        print(f"Entrada {tuple(int(x) for x in entradas)} | Esperado: {int(desejado)} | Obtido: {obtido}  [{status}]")

    print(f"Acuracia final: {acertos}/{len(dados)} (nao converge: problema nao linearmente separavel)\n")


def treinar_mlp_backpropagation(dados, taxa_aprendizagem=0.5, epocas=10000, semente=42):
    """
    Implementa uma rede MLP (2 entradas -> 2 neuronios ocultos -> 1 saida)
    treinada com o algoritmo Backpropagation (Rumelhart, Hinton & Williams, 1986).
    """
    random.seed(semente)

    # Pesos e bias da camada oculta (2 neuronios, 2 entradas cada)
    w_oculta = [[random.uniform(-1.0, 1.0) for _ in range(2)] for _ in range(2)]
    b_oculta = [random.uniform(-1.0, 1.0) for _ in range(2)]

    # Pesos e bias da camada de saida (1 neuronio, 2 entradas vindas da camada oculta)
    w_saida = [random.uniform(-1.0, 1.0) for _ in range(2)]
    b_saida = random.uniform(-1.0, 1.0)

    erro_quadratico_medio = 0.0

    for _ in range(epocas):
        soma_erros_quad = 0.0

        for entradas, desejado in dados:
            # --- 1. Propagacao direta (Forward pass) ---
            saidas_ocultas = []
            for j in range(2):
                v_j = w_oculta[j][0] * entradas[0] + w_oculta[j][1] * entradas[1] + b_oculta[j]
                saidas_ocultas.append(sigmoide(v_j))

            v_saida = w_saida[0] * saidas_ocultas[0] + w_saida[1] * saidas_ocultas[1] + b_saida
            y_saida = sigmoide(v_saida)

            # Erro na saida
            erro = desejado - y_saida
            soma_erros_quad += 0.5 * (erro ** 2)

            # --- 2. Retropropagacao do erro (Backward pass) ---
            grad_saida = erro * derivada_sigmoide(y_saida)

            grad_oculta = [
                (grad_saida * w_saida[j]) * derivada_sigmoide(saidas_ocultas[j])
                for j in range(2)
            ]

            # Atualizacao dos pesos da camada de saida
            for j in range(2):
                w_saida[j] += taxa_aprendizagem * grad_saida * saidas_ocultas[j]
            b_saida += taxa_aprendizagem * grad_saida

            # Atualizacao dos pesos da camada oculta
            for j in range(2):
                for i in range(2):
                    w_oculta[j][i] += taxa_aprendizagem * grad_oculta[j] * entradas[i]
                b_oculta[j] += taxa_aprendizagem * grad_oculta[j]

        erro_quadratico_medio = soma_erros_quad / len(dados)

    print("=== 2. REDE MLP (2-2-1) COM BACKPROPAGATION ===")
    print(f"Apos {epocas} epocas -> Erro quadratico medio final: {erro_quadratico_medio:.6f}")

    acertos = 0
    for entradas, desejado in dados:
        saidas_ocultas = [
            sigmoide(w_oculta[j][0] * entradas[0] + w_oculta[j][1] * entradas[1] + b_oculta[j])
            for j in range(2)
        ]
        y_saida = sigmoide(w_saida[0] * saidas_ocultas[0] + w_saida[1] * saidas_ocultas[1] + b_saida)
        classe = 1 if y_saida >= 0.5 else 0
        status = "OK" if classe == int(desejado) else "ERRO"
        if status == "OK":
            acertos += 1
        print(
            f"Entrada {tuple(int(x) for x in entradas)} | Esperado: {int(desejado)} "
            f"| Saida continua: {y_saida:.4f} -> Classe: {classe}  [{status}]"
        )

    print(f"Acuracia final: {acertos}/{len(dados)} (fronteira nao linear aprendida automaticamente)")


if __name__ == "__main__":
    treinar_perceptron_simples(DADOS_XOR)
    treinar_mlp_backpropagation(DADOS_XOR)