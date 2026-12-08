# coding: utf-8

class Regra:
    """Representa uma regra de produção (SE premissas ENTÃO conclusão)."""

    def __init__(self, codigo, premissas, conclusao, prioridade, explicacao):
        self.codigo = codigo
        self.premissas = premissas        # Ex: {'prato': 'carne_vermelha'}
        self.conclusao = conclusao        # Ex: ('cor_vinho', 'tinto')
        self.prioridade = prioridade      # Usada pela Agenda na resolução de conflitos
        self.explicacao = explicacao

    def satisfeita(self, memoria_de_trabalho):
        """Verifica se todas as premissas estão presentes na Memória de Trabalho."""
        return all(
            memoria_de_trabalho.get(chave) == valor
            for chave, valor in self.premissas.items()
        )


class SistemaEspecialistaVinhos:
    """
    Implementação didática de um Sistema Especialista baseado em regras,
    estruturado conforme os módulos de Giarratano e Riley (2005):
    Base de Conhecimento, Memória de Trabalho, Motor de Inferência,
    Agenda e Módulo de Explicação.
    """

    def __init__(self, base_de_conhecimento):
        self.base_de_conhecimento = base_de_conhecimento
        self.memoria_de_trabalho = {}
        self.trilha_de_explicacao = []

    def reiniciar(self, fatos_iniciais):
        self.memoria_de_trabalho = dict(fatos_iniciais)
        self.trilha_de_explicacao = []

    def construir_agenda(self):
        """
        Seleciona regras cujas premissas foram satisfeitas e cuja conclusão
        ainda não foi estabelecida, ordenando-as por prioridade decrescente.
        """
        regras_prontas = [
            regra for regra in self.base_de_conhecimento
            if regra.satisfeita(self.memoria_de_trabalho)
            and regra.conclusao[0] not in self.memoria_de_trabalho
        ]
        regras_prontas.sort(key=lambda r: r.prioridade, reverse=True)
        return regras_prontas

    def motor_de_inferencia(self):
        """Executa o ciclo de encadeamento para frente (forward chaining)."""
        while True:
            agenda = self.construir_agenda()
            if not agenda:
                break

            # Resolução de conflitos: dispara a regra de maior prioridade da Agenda
            regra_escolhida = agenda[0]
            chave, valor = regra_escolhida.conclusao
            self.memoria_de_trabalho[chave] = valor

            conflito_info = ""
            if len(agenda) > 1:
                outras = ", ".join(r.codigo for r in agenda[1:])
                conflito_info = f" [Agenda priorizou {regra_escolhida.codigo} sobre: {outras}]"

            self.trilha_de_explicacao.append(
                f"{regra_escolhida.codigo} (prioridade {regra_escolhida.prioridade}): "
                f"{regra_escolhida.explicacao} -> Inferido: {chave} = '{valor}'.{conflito_info}"
            )

    def exibir_resultado(self):
        """Interface de saída e Módulo de Explicação."""
        print("\n--- RESULTADO DA INFERÊNCIA ---")
        recomendacao = self.memoria_de_trabalho.get("recomendacao")

        if recomendacao:
            print(f"Vinho recomendado: {recomendacao}")
        else:
            print("Não foi possível gerar uma recomendação.")
            print("Motivo: os fatos informados fogem às regras da Base de Conhecimento.")

        print("\n--- MÓDULO DE EXPLICAÇÃO (Cadeia de Regras Disparadas) ---")
        if not self.trilha_de_explicacao:
            print("Nenhuma regra foi ativada para os dados informados.")
        else:
            for passo, registro in enumerate(self.trilha_de_explicacao, start=1):
                print(f"{passo}. {registro}")

        print(f"\nMemória de Trabalho final: {self.memoria_de_trabalho}\n")


def criar_base_de_conhecimento():
    """Define as regras de produção do domínio de harmonização de vinhos."""
    return [
        # Camada 1: Inferência de características desejadas do vinho
        Regra("R1", {"prato": "carne_vermelha"}, ("cor_vinho", "tinto"), 10,
              "Carnes vermelhas harmonizam com vinhos tintos"),
        Regra("R2", {"prato": "peixe"}, ("cor_vinho", "branco"), 10,
              "Peixes harmonizam com vinhos brancos"),
        Regra("R3", {"prato": "ave", "molho": "cremoso"}, ("cor_vinho", "branco"), 10,
              "Aves com molho cremoso pedem vinho branco"),
        Regra("R4", {"prato": "ave", "molho": "tomate"}, ("cor_vinho", "tinto"), 10,
              "Aves com molho de tomate harmonizam com vinho tinto"),
        Regra("R5", {"molho": "picante"}, ("corpo", "encorpado"), 9,
              "Molhos picantes exigem vinhos de maior corpo"),
        Regra("R6", {"prato": "carne_vermelha", "preparo": "grelhado"}, ("corpo", "encorpado"), 8,
              "Carne vermelha grelhada pede vinho encorpado"),
        Regra("R7", {"prato": "peixe", "preparo": "grelhado"}, ("corpo", "leve"), 8,
              "Peixe grelhado harmoniza com vinho leve"),
        Regra("R8", {"prato": "ave"}, ("corpo", "medio"), 8,
              "Aves costumam pedir vinhos de corpo médio"),
        Regra("R9", {"molho": "cremoso"}, ("acidez", "alta"), 7,
              "Molhos cremosos requerem acidez elevada para equilibrar a gordura"),
        Regra("R10", {"cor_vinho": "tinto", "preparo": "grelhado"}, ("taninos", "altos"), 7,
              "Vinhos tintos para grelhados beneficiam-se de taninos pronunciados"),

        # Camada 2: Recomendação final (regras mais específicas têm prioridade maior)
        Regra("R11", {"cor_vinho": "tinto", "corpo": "encorpado", "taninos": "altos"},
              ("recomendacao", "Cabernet Sauvignon ou Malbec"), 6,
              "Tinto encorpado com taninos altos aponta para Cabernet Sauvignon ou Malbec"),
        Regra("R12", {"cor_vinho": "tinto", "corpo": "encorpado"},
              ("recomendacao", "Syrah / Shiraz"), 5,
              "Tinto encorpado sugere Syrah / Shiraz"),
        Regra("R13", {"cor_vinho": "tinto", "corpo": "medio"},
              ("recomendacao", "Pinot Noir ou Merlot"), 5,
              "Tinto de corpo médio sugere Pinot Noir ou Merlot"),
        Regra("R14", {"cor_vinho": "branco", "acidez": "alta"},
              ("recomendacao", "Chardonnay com boa acidez"), 6,
              "Branco com acidez alta aponta para Chardonnay"),
        Regra("R15", {"cor_vinho": "branco", "corpo": "leve"},
              ("recomendacao", "Sauvignon Blanc ou Pinot Grigio"), 5,
              "Branco leve sugere Sauvignon Blanc ou Pinot Grigio"),
    ]


def loop_interativo():
    sistema = SistemaEspecialistaVinhos(criar_base_de_conhecimento())
    print("=== Mini Sistema Especialista: Harmonização de Vinhos ===")
    print("Opções conhecidas -> Prato: carne_vermelha | peixe | ave")
    print("                  -> Preparo: grelhado | assado | cozido")
    print("                  -> Molho: cremoso | tomate | picante | nenhum")
    print("Digite 'sair' no prato para encerrar.\n")

    while True:
        prato = input("Prato principal > ").strip().lower()
        if prato == "sair":
            print("Até logo!")
            break
        preparo = input("Modo de preparo > ").strip().lower()
        molho = input("Tipo de molho   > ").strip().lower()

        sistema.reiniciar({"prato": prato, "preparo": preparo, "molho": molho})
        sistema.motor_de_inferencia()
        sistema.exibir_resultado()


if __name__ == "__main__":
    loop_interativo()