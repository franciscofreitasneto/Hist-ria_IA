# coding: utf-8
import random
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers

# Reprodutibilidade
random.seed(42)
np.random.seed(42)
keras.utils.set_random_seed(42)

# 1. Definicao da linguagem hipotetica (10 vocabulos + 0 para <PAD>)
POSITIVOS = ["bom", "belo", "claro", "leve"]
NEGATIVOS = ["mau", "feio", "escuro", "duro"]
VOCABULARIO = POSITIVOS + NEGATIVOS + ["nao", "mas"]
PALAVRA_PARA_ID = {palavra: idx + 1 for idx, palavra in enumerate(VOCABULARIO)}


def gerar_corpus_espelhado():
    """
    Gera pares de frases com exatamente as mesmas palavras em ordens opostas.
    Sintaxe: <Clausula_1> mas <Clausula_2>
    Polaridade final: definida pela 2a clausula (com 'nao' invertendo o termo seguinte).
    """
    clausulas_pos = [[p] for p in POSITIVOS] + [["nao", n] for n in NEGATIVOS]
    clausulas_neg = [[n] for n in NEGATIVOS] + [["nao", p] for p in POSITIVOS]

    pares = []
    for c_pos in clausulas_pos:
        for c_neg in clausulas_neg:
            frase_negativa = c_pos + ["mas"] + c_neg  # 2a clausula negativa -> 0
            frase_positiva = c_neg + ["mas"] + c_pos  # 2a clausula positiva -> 1
            pares.append(((frase_negativa, 0), (frase_positiva, 1)))
    return pares


def codificar_bag_of_words(frases):
    """Representacao estatica para a MLP: conta palavras e descarta a ordem."""
    matriz = np.zeros((len(frases), len(VOCABULARIO)), dtype="float32")
    for i, frase in enumerate(frases):
        for palavra in frase:
            matriz[i, PALAVRA_PARA_ID[palavra] - 1] += 1.0
    return matriz


def codificar_sequencias(frases, tamanho_maximo):
    """Representacao sequencial para a RNN: preserva a ordem com padding a esquerda."""
    matriz = np.zeros((len(frases), tamanho_maximo), dtype="int32")
    for i, frase in enumerate(frases):
        ids = [PALAVRA_PARA_ID[p] for p in frase]
        matriz[i, -len(ids):] = ids
    return matriz


# 2. Divisao do corpus por pares (52 pares para treino / 12 pares ineditos para teste)
pares = gerar_corpus_espelhado()
random.shuffle(pares)

pares_treino = pares[:52]
pares_teste = pares[52:]

frases_treino = [f for par in pares_treino for f, _ in par]
y_treino = np.array([y for par in pares_treino for _, y in par], dtype="float32")

frases_teste = [f for par in pares_teste for f, _ in par]
y_teste = np.array([y for par in pares_teste for _, y in par], dtype="float32")

tamanho_max = max(len(f) for f in frases_treino + frases_teste)

X_treino_bow = codificar_bag_of_words(frases_treino)
X_teste_bow = codificar_bag_of_words(frases_teste)

X_treino_seq = codificar_sequencias(frases_treino, tamanho_max)
X_teste_seq = codificar_sequencias(frases_teste, tamanho_max)

# 3. Modelo 1: MLP classica (entrada estatica Bag-of-Words)
mlp = keras.Sequential([
    layers.Input(shape=(len(VOCABULARIO),)),
    layers.Dense(16, activation="relu"),
    layers.Dense(1, activation="sigmoid"),
])
mlp.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.01),
    loss="binary_crossentropy",
    metrics=["accuracy"],
)
mlp.fit(X_treino_bow, y_treino, epochs=80, batch_size=16, verbose=0)

# 4. Modelo 2: RNN (leitura sequencial com estado oculto recorrente)
# Obs.: Para textos longos, basta trocar SimpleRNN(16) por LSTM(16).
rnn = keras.Sequential([
    layers.Input(shape=(tamanho_max,)),
    layers.Embedding(input_dim=len(VOCABULARIO) + 1, output_dim=8, mask_zero=True),
    layers.SimpleRNN(16),
    layers.Dense(1, activation="sigmoid"),
])
rnn.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.01),
    loss="binary_crossentropy",
    metrics=["accuracy"],
)
rnn.fit(X_treino_seq, y_treino, epochs=80, batch_size=16, verbose=0)

# 5. Avaliacao comparativa
_, acc_mlp = mlp.evaluate(X_teste_bow, y_teste, verbose=0)
_, acc_rnn = rnn.evaluate(X_teste_seq, y_teste, verbose=0)

print(f"Acuracia no teste -> MLP (Bag-of-Words): {acc_mlp:.2%}")
print(f"Acuracia no teste -> RNN (Sequencial)  : {acc_rnn:.2%}\n")

print("=== COMPARACAO EM PARES ESPELHADOS INEDITOS (TESTE) ===")
preds_mlp = mlp.predict(X_teste_bow, verbose=0).ravel()
preds_rnn = rnn.predict(X_teste_seq, verbose=0).ravel()

for idx in range(0, 6, 2):  # Exibe os 3 primeiros pares do conjunto de teste
    for j in (idx, idx + 1):
        texto = " ".join(frases_teste[j])
        esperado = "POSITIVO" if y_teste[j] == 1 else "NEGATIVO"
        cls_mlp = "POSITIVO" if preds_mlp[j] >= 0.5 else "NEGATIVO"
        cls_rnn = "POSITIVO" if preds_rnn[j] >= 0.5 else "NEGATIVO"
        print(
            f"Frase: '{texto:<22}' | Real: {esperado:<8} "
            f"| MLP: {preds_mlp[j]:.2f} ({cls_mlp:<8}) "
            f"| RNN: {preds_rnn[j]:.2f} ({cls_rnn:<8})"
        )
    print("-" * 82)