# 🎧 Análise de Atendimento Pós-venda (Python + Pandas + SQL)

Análise de um mês de chamados de **SAC / pós-venda de varejo** — trocas, entregas atrasadas, produtos com defeito e estornos — com os indicadores que uma liderança de atendimento acompanha no dia a dia.

## 💡 De onde veio a ideia

Trabalhei de **2019 a 2026 no varejo** (Magazine Luiza, Cobasi, Mega Vestcasa e outras), com atendimento consultivo, dúvidas de pós-venda e conciliação de caixa. Os problemas que mais geravam reclamação eram sempre os mesmos: **entrega atrasada, estorno demorado e troca de produto**.

Este projeto responde a perguntas que eu ouvia da liderança:
- *Quais tipos de chamado mais estouram o prazo?*
- *Qual canal atende melhor?*
- *Quem do time está resolvendo rápido sem perder a qualidade?*

## 📊 Indicadores calculados

| Indicador | O que mede |
|---|---|
| **TMR** | Tempo médio de resolução em horas |
| **% no SLA** | Chamados resolvidos dentro do prazo (padrão: 24h) |
| **CSAT** | % de clientes satisfeitos (notas 4 e 5) |
| **Taxa de reabertura** | Chamados que voltaram porque o problema não foi resolvido |
| **Rankings** | Por categoria, canal e agente |

## 🔎 Principais achados (dados de exemplo)

```
Total de chamados....................... 240
Tempo médio de resolução (h)............ 19.3
Resolvidos dentro do SLA de 24h......... 66.7%
CSAT (notas 4 e 5)...................... 55.9%
Taxa de reabertura...................... 6.2%

>> Ponto de atenção: 'Pagamento/Estorno' tem o menor % de chamados resolvidos no SLA (37.9%).
```

- **Pagamento/Estorno** e **Entrega atrasada** passam do SLA na média e têm o CSAT mais baixo — são os dois maiores ofensores.
- **Chat do site** é o canal mais rápido (15h) e com maior % no SLA (80%).
- **Ana Silva** combina o menor tempo de resolução com a maior nota média — boa referência para treinar o restante do time.

![Chamados por categoria](imagens/categorias.png)

![Agentes: tempo x satisfação](imagens/agentes.png)

![Evolução semanal](imagens/evolucao_semanal.png)

## 🚀 Como usar

```bash
pip install -r requirements.txt

python src/analise_atendimento.py           # SLA padrão de 24h
python src/analise_atendimento.py --sla 48  # outro SLA
```

Os gráficos são salvos na pasta `imagens/`.

## 🗄️ Versão em SQL

Em [`sql/relatorios_atendimento.sql`](sql/relatorios_atendimento.sql): criação da tabela de chamados e consultas de desempenho por agente, principais ofensores do SLA, satisfação por canal e fila de chamados pendentes — usando `GROUP BY`, `HAVING`, `CASE WHEN` e agregações.

```bash
sqlite3 sac.db < sql/relatorios_atendimento.sql
```

## 🛠️ Tecnologias

**Python** · **Pandas** (agrupamentos e indicadores) · **Matplotlib / Seaborn** (gráficos) · **SQL**

## 📁 Estrutura

```
├── dados/chamados_pos_venda.csv     # 240 chamados fictícios
├── src/analise_atendimento.py       # script principal
├── sql/relatorios_atendimento.sql   # versão em SQL
└── imagens/                         # gráficos gerados
```

> Os dados e nomes deste repositório são fictícios e servem apenas para demonstração.

---
Feito por **Marcos André Sousa Cardoso** · [LinkedIn](https://www.linkedin.com/in/marcsou777) · [GitHub](https://github.com/Marcos-Sousa-EXE)
