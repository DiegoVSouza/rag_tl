"""Corpus sintético determinístico: políticas internas de uma empresa fictícia.

Cada fato vira um documento curto. Nada aqui é dado real de cliente — é um
corpus fabricado especificamente para testar o harness de avaliação (ver
CLAUDE.md e specs/01-corpus-e-eval-set.md).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    id: str
    categoria: str
    texto: str


@dataclass(frozen=True)
class Fact:
    id: str
    categoria: str
    fato: str  # a frase-fato, vira o corpo do documento
    pergunta: str  # pergunta natural que esse fato responde
    resposta_chave: str  # substring que deve aparecer numa resposta correta

    def as_document(self) -> Document:
        return Document(id=self.id, categoria=self.categoria, texto=self.fato)


# 10 fatos por categoria = 40 documentos. Determinístico: nenhuma geração
# aleatória, então rodar duas vezes produz exatamente o mesmo corpus.
FACTS: list[Fact] = [
    # --- RH ---------------------------------------------------------------
    Fact("rh-01", "RH", "O prazo para solicitar reembolso de despesas é de 15 dias úteis após a data da despesa.", "Qual o prazo para solicitar reembolso de despesas?", "15 dias úteis"),
    Fact("rh-02", "RH", "Férias devem ser solicitadas com no mínimo 30 dias de antecedência da data desejada.", "Com quanta antecedência preciso solicitar férias?", "30 dias"),
    Fact("rh-03", "RH", "O plano de saúde tem carência de 60 dias para novos colaboradores antes da cobertura entrar em vigor.", "Qual a carência do plano de saúde para novos colaboradores?", "60 dias"),
    Fact("rh-04", "RH", "O horário de trabalho padrão é das 8h às 18h, com 1 hora de intervalo para almoço.", "Qual é o horário de trabalho padrão?", "8h às 18h"),
    Fact("rh-05", "RH", "Licença maternidade tem duração de 180 dias corridos, conforme programa empresa cidadã.", "Quantos dias dura a licença maternidade?", "180 dias"),
    Fact("rh-06", "RH", "Avaliações de desempenho ocorrem semestralmente, em junho e dezembro.", "Com que frequência ocorrem as avaliações de desempenho?", "semestralmente"),
    Fact("rh-07", "RH", "Vale-refeição é creditado no quinto dia útil de cada mês.", "Quando o vale-refeição é creditado?", "quinto dia útil"),
    Fact("rh-08", "RH", "Colaboradores têm direito a 3 dias de licença por falecimento de familiar de primeiro grau.", "Quantos dias de licença por falecimento de familiar próximo?", "3 dias"),
    Fact("rh-09", "RH", "O programa de indicação paga um bônus de R$ 1.000 quando o indicado completa 90 dias na empresa.", "Quanto paga o programa de indicação de funcionários?", "R$ 1.000"),
    Fact("rh-10", "RH", "Treinamentos obrigatórios de compliance devem ser concluídos em até 30 dias após a contratação.", "Em quanto tempo o treinamento de compliance deve ser concluído?", "30 dias"),
    # --- TI -----------------------------------------------------------------
    Fact("ti-01", "TI", "Senhas de acesso aos sistemas internos expiram a cada 90 dias e devem ser trocadas pelo colaborador.", "De quanto em quanto tempo a senha expira?", "90 dias"),
    Fact("ti-02", "TI", "O uso de VPN é obrigatório para acessar sistemas internos fora do escritório.", "É obrigatório usar VPN fora do escritório?", "obrigatório"),
    Fact("ti-03", "TI", "Backups dos servidores de produção rodam diariamente às 2h da manhã.", "Que horas os backups diários rodam?", "2h da manhã"),
    Fact("ti-04", "TI", "O SLA padrão do helpdesk de TI para chamados de prioridade normal é de 4 horas úteis.", "Qual o SLA do helpdesk para chamados normais?", "4 horas úteis"),
    Fact("ti-05", "TI", "Dispositivos pessoais (BYOD) não têm permissão para acessar sistemas internos da empresa.", "Dispositivos pessoais podem acessar os sistemas internos?", "não"),
    Fact("ti-06", "TI", "Autenticação de dois fatores é obrigatória para todos os acessos administrativos.", "A autenticação de dois fatores é obrigatória para acessos administrativos?", "obrigatória"),
    Fact("ti-07", "TI", "Solicitações de novo software precisam de aprovação do gestor e da equipe de segurança da informação.", "Quem precisa aprovar a solicitação de um novo software?", "gestor e da equipe de segurança"),
    Fact("ti-08", "TI", "Contas de ex-colaboradores são desativadas em até 24 horas após o desligamento.", "Em quanto tempo a conta de um ex-colaborador é desativada?", "24 horas"),
    Fact("ti-09", "TI", "O ambiente de homologação é atualizado com os dados de produção anonimizados toda sexta-feira.", "Quando o ambiente de homologação é atualizado?", "sexta-feira"),
    Fact("ti-10", "TI", "Notebooks corporativos têm criptografia de disco habilitada por padrão desde a entrega.", "Notebooks corporativos vêm com criptografia de disco?", "sim"),
    # --- Financeiro -----------------------------------------------------------
    Fact("fin-01", "Financeiro", "Notas fiscais de fornecedores devem ser enviadas até o dia 5 de cada mês para entrar no pagamento do mês.", "Até quando as notas fiscais devem ser enviadas?", "dia 5"),
    Fact("fin-02", "Financeiro", "O limite de reembolso para alimentação em viagens a trabalho é de R$ 200 por dia.", "Qual o limite diário de reembolso de alimentação em viagem?", "R$ 200"),
    Fact("fin-03", "Financeiro", "Pagamentos a fornecedores são realizados em até 30 dias após a aprovação da nota fiscal.", "Em quanto tempo o fornecedor é pago após aprovação da nota?", "30 dias"),
    Fact("fin-04", "Financeiro", "Toda requisição de compra precisa informar um centro de custo válido.", "É obrigatório informar centro de custo numa requisição de compra?", "obrigatório"),
    Fact("fin-05", "Financeiro", "Adiantamentos de viagem cobrem até 70% do valor total estimado da viagem.", "Qual o percentual máximo de adiantamento de viagem?", "70%"),
    Fact("fin-06", "Financeiro", "Compras acima de R$ 10.000 exigem no mínimo três cotações de fornecedores diferentes.", "A partir de qual valor são exigidas três cotações?", "R$ 10.000"),
    Fact("fin-07", "Financeiro", "O fechamento contábil mensal ocorre até o terceiro dia útil do mês seguinte.", "Até quando ocorre o fechamento contábil mensal?", "terceiro dia útil"),
    Fact("fin-08", "Financeiro", "Despesas de cartão corporativo devem ser prestadas de contas em até 10 dias úteis.", "Em quanto tempo a despesa de cartão corporativo deve ser prestada de contas?", "10 dias úteis"),
    Fact("fin-09", "Financeiro", "O orçamento anual de cada área é revisado trimestralmente pelo comitê financeiro.", "Com que frequência o orçamento anual é revisado?", "trimestralmente"),
    Fact("fin-10", "Financeiro", "Reembolsos aprovados são pagos junto com a folha de pagamento do mês seguinte.", "Quando os reembolsos aprovados são pagos?", "folha de pagamento do mês seguinte"),
    # --- Operações ------------------------------------------------------------
    Fact("op-01", "Operações", "O SLA de entrega padrão para a região metropolitana é de 5 dias úteis.", "Qual o SLA de entrega para a região metropolitana?", "5 dias úteis"),
    Fact("op-02", "Operações", "Devoluções de produto são aceitas em até 7 dias corridos após o recebimento.", "Em quantos dias é possível devolver um produto?", "7 dias corridos"),
    Fact("op-03", "Operações", "A reposição automática de estoque é acionada quando o nível cai abaixo de 20% da capacidade.", "A partir de qual percentual de estoque a reposição automática é acionada?", "20%"),
    Fact("op-04", "Operações", "Fornecedores classificados como críticos passam por reavaliação de desempenho trimestral.", "Com que frequência fornecedores críticos são reavaliados?", "trimestral"),
    Fact("op-05", "Operações", "Auditorias internas de processo ocorrem semestralmente em todas as unidades.", "Com que frequência ocorrem as auditorias internas de processo?", "semestralmente"),
    Fact("op-06", "Operações", "Incidentes de segurança operacional devem ser reportados em até 2 horas após identificados.", "Em quanto tempo um incidente de segurança operacional deve ser reportado?", "2 horas"),
    Fact("op-07", "Operações", "O tempo médio de setup de linha de produção é de 45 minutos entre lotes diferentes.", "Qual o tempo médio de setup entre lotes de produção?", "45 minutos"),
    Fact("op-08", "Operações", "Motoristas da frota própria passam por check-up médico anual obrigatório.", "Com que frequência motoristas da frota fazem check-up médico?", "anual"),
    Fact("op-09", "Operações", "Pedidos com prioridade expressa têm SLA reduzido para 24 horas na região metropolitana.", "Qual o SLA de pedidos com prioridade expressa?", "24 horas"),
    Fact("op-10", "Operações", "Estoques passam por contagem cíclica quinzenal para conciliação com o sistema.", "Com que frequência ocorre a contagem cíclica de estoque?", "quinzenal"),
]


def build_corpus() -> list[Document]:
    """Determinístico: mesma lista de fatos, mesma ordem, sempre."""
    return [f.as_document() for f in FACTS]


def facts_by_id() -> dict[str, Fact]:
    return {f.id: f for f in FACTS}
