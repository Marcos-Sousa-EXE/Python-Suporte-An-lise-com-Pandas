-- Relatórios de atendimento pós-venda em SQL.
-- Cria a tabela de chamados, insere uma amostra e calcula os indicadores do SAC.
-- Testado no SQLite: sqlite3 sac.db < sql/relatorios_atendimento.sql

DROP TABLE IF EXISTS chamados;
CREATE TABLE chamados (
    id_chamado             INT PRIMARY KEY,
    data_abertura          DATETIME NOT NULL,
    canal                  VARCHAR(30),
    categoria              VARCHAR(50),
    agente                 VARCHAR(100),
    status                 VARCHAR(20),     -- Resolvido | Em andamento | Reaberto
    tempo_resolucao_horas  DECIMAL(6, 1),   -- NULL enquanto está em andamento
    nota_satisfacao        INT              -- 1 a 5, NULL se o cliente não avaliou
);

INSERT INTO chamados VALUES
(1001, '2026-10-01 09:10', 'WhatsApp',     'Troca/Devolução',      'Ana Silva',     'Resolvido',     12.5, 5),
(1002, '2026-10-01 10:45', 'Telefone',     'Entrega atrasada',     'Carlos Souza',  'Resolvido',     41.0, 2),
(1003, '2026-10-01 11:30', 'Chat do site', 'Dúvida sobre produto', 'Beatriz Lima',  'Resolvido',      3.2, 5),
(1004, '2026-10-02 08:20', 'E-mail',       'Pagamento/Estorno',    'Diego Rocha',   'Reaberto',      52.0, 1),
(1005, '2026-10-02 14:05', 'WhatsApp',     'Produto com defeito',  'Juliana Alves', 'Resolvido',     22.0, 4),
(1006, '2026-10-02 16:40', 'Loja física',  'Elogio',               'Ana Silva',     'Resolvido',      1.0, 5),
(1007, '2026-10-03 09:00', 'Telefone',     'Entrega atrasada',     'Beatriz Lima',  'Resolvido',     28.5, 3),
(1008, '2026-10-03 10:15', 'WhatsApp',     'Troca/Devolução',      'Carlos Souza',  'Resolvido',     19.0, 4),
(1009, '2026-10-03 13:50', 'Chat do site', 'Pagamento/Estorno',    'Juliana Alves', 'Em andamento',  NULL, NULL),
(1010, '2026-10-04 11:25', 'E-mail',       'Produto com defeito',  'Diego Rocha',   'Resolvido',     30.0, 3),
(1011, '2026-10-04 15:10', 'WhatsApp',     'Entrega atrasada',     'Ana Silva',     'Resolvido',     18.0, 4),
(1012, '2026-10-05 09:35', 'Telefone',     'Dúvida sobre produto', 'Carlos Souza',  'Resolvido',      6.5, 4);


-- 1. Desempenho por agente (somente chamados finalizados)
--    SLA = resolvido em até 24 horas; CSAT = % de notas 4 e 5
SELECT
    agente,
    COUNT(*)                                                             AS chamados,
    ROUND(AVG(tempo_resolucao_horas), 1)                                 AS tmr_horas,
    ROUND(100.0 * SUM(CASE WHEN tempo_resolucao_horas <= 24 THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                                 AS pct_sla,
    ROUND(AVG(nota_satisfacao), 2)                                       AS nota_media,
    ROUND(100.0 * SUM(CASE WHEN nota_satisfacao >= 4 THEN 1 ELSE 0 END)
          / COUNT(nota_satisfacao), 1)                                   AS csat_pct
FROM chamados
WHERE status <> 'Em andamento'
GROUP BY agente
ORDER BY nota_media DESC;


-- 2. Categorias que mais estouram o SLA (principais ofensores)
SELECT
    categoria,
    COUNT(*)                                                         AS chamados,
    SUM(CASE WHEN tempo_resolucao_horas > 24 THEN 1 ELSE 0 END)      AS fora_do_sla,
    ROUND(AVG(tempo_resolucao_horas), 1)                             AS tmr_horas
FROM chamados
WHERE status <> 'Em andamento'
GROUP BY categoria
HAVING SUM(CASE WHEN tempo_resolucao_horas > 24 THEN 1 ELSE 0 END) > 0
ORDER BY fora_do_sla DESC, tmr_horas DESC;


-- 3. Volume e satisfação por canal de atendimento
SELECT
    canal,
    COUNT(*)                         AS chamados,
    ROUND(AVG(nota_satisfacao), 2)   AS nota_media
FROM chamados
GROUP BY canal
ORDER BY chamados DESC;


-- 4. Fila atual: chamados em aberto ou reabertos que precisam de ação
SELECT id_chamado, data_abertura, categoria, agente, status
FROM chamados
WHERE status IN ('Em andamento', 'Reaberto')
ORDER BY data_abertura;
