-- Área de dados da Livraria Norte.
-- Estas views são criadas no banco de homologação, depois do script entregável.
-- O SQLite exige que a view esteja no mesmo banco das tabelas que ela lê.
-- O painel não recalcula nada por conta própria: ele só consulta estas views.

DROP VIEW IF EXISTS vw_resumo_vendas;
DROP VIEW IF EXISTS vw_vendas_mensais;
DROP VIEW IF EXISTS vw_vendas_por_loja;
DROP VIEW IF EXISTS vw_margem_por_categoria;
DROP VIEW IF EXISTS vw_margem_por_livro;
DROP VIEW IF EXISTS vw_pareto_livros;
DROP VIEW IF EXISTS vw_qualidade_modelo;

CREATE VIEW vw_resumo_vendas AS
SELECT
  ROUND(SUM(valor_liquido), 2) AS receita,
  ROUND(SUM(margem), 2) AS margem,
  ROUND(SUM(margem) / NULLIF(SUM(valor_liquido), 0), 4) AS margem_percentual,
  COUNT(DISTINCT numero_pedido) AS pedidos,
  SUM(quantidade) AS unidades,
  COUNT(*) AS itens
FROM fato_venda;

CREATE VIEW vw_vendas_mensais AS
SELECT
  t.ano AS ano,
  t.mes AS mes,
  t.nome_mes AS nome_mes,
  ROUND(SUM(f.valor_liquido), 2) AS receita,
  SUM(f.quantidade) AS unidades,
  COUNT(DISTINCT f.numero_pedido) AS pedidos,
  ROUND(SUM(f.margem), 2) AS margem
FROM fato_venda f
JOIN dim_tempo t ON t.sk_tempo = f.sk_tempo
GROUP BY t.ano, t.mes, t.nome_mes
ORDER BY t.ano, t.mes;

CREATE VIEW vw_vendas_por_loja AS
SELECT
  j.nome AS loja,
  j.cidade AS cidade,
  j.uf AS uf,
  ROUND(SUM(f.valor_liquido), 2) AS receita,
  ROUND(SUM(f.margem), 2) AS margem,
  COUNT(DISTINCT f.numero_pedido) AS pedidos
FROM fato_venda f
JOIN dim_loja j ON j.sk_loja = f.sk_loja
GROUP BY j.sk_loja, j.nome, j.cidade, j.uf
ORDER BY receita DESC;

CREATE VIEW vw_margem_por_categoria AS
SELECT
  l.categoria AS categoria,
  ROUND(SUM(f.valor_liquido), 2) AS receita,
  ROUND(SUM(f.custo_total), 2) AS custo,
  ROUND(SUM(f.margem), 2) AS margem,
  ROUND(SUM(f.margem) / NULLIF(SUM(f.valor_liquido), 0), 4) AS margem_percentual
FROM fato_venda f
JOIN dim_livro l ON l.sk_livro = f.sk_livro
GROUP BY l.categoria
ORDER BY margem DESC;

CREATE VIEW vw_margem_por_livro AS
SELECT
  l.titulo AS titulo,
  l.categoria AS categoria,
  ROUND(SUM(f.valor_liquido), 2) AS receita,
  ROUND(SUM(f.custo_total), 2) AS custo,
  ROUND(SUM(f.margem), 2) AS margem,
  ROUND(SUM(f.margem) / NULLIF(SUM(f.valor_liquido), 0), 4) AS margem_percentual
FROM fato_venda f
JOIN dim_livro l ON l.sk_livro = f.sk_livro
GROUP BY l.sk_livro, l.titulo, l.categoria
ORDER BY margem ASC;

-- Curva ABC: o item que atravessa 80% ainda é classe A.
CREATE VIEW vw_pareto_livros AS
WITH base AS (
  SELECT
    l.sk_livro AS sk_livro,
    l.titulo AS titulo,
    l.autor AS autor,
    l.categoria AS categoria,
    ROUND(SUM(f.valor_liquido), 2) AS receita,
    SUM(f.quantidade) AS unidades
  FROM fato_venda f
  JOIN dim_livro l ON l.sk_livro = f.sk_livro
  GROUP BY l.sk_livro, l.titulo, l.autor, l.categoria
),
ordenado AS (
  SELECT
    base.titulo AS titulo,
    base.autor AS autor,
    base.categoria AS categoria,
    base.receita AS receita,
    base.unidades AS unidades,
    ROUND(SUM(base.receita) OVER (
      ORDER BY base.receita DESC, base.titulo
      ROWS UNBOUNDED PRECEDING
    ), 2) AS receita_acumulada,
    ROUND(SUM(base.receita) OVER (), 2) AS receita_total
  FROM base
)
SELECT
  titulo,
  autor,
  categoria,
  receita,
  unidades,
  receita_acumulada,
  receita_total,
  ROUND(receita / NULLIF(receita_total, 0), 4) AS participacao,
  ROUND(receita_acumulada / NULLIF(receita_total, 0), 4) AS percentual_acumulado,
  CASE
    WHEN (receita_acumulada - receita) / NULLIF(receita_total, 0) < 0.80 THEN 'A'
    WHEN (receita_acumulada - receita) / NULLIF(receita_total, 0) < 0.95 THEN 'B'
    ELSE 'C'
  END AS classe_abc
FROM ordenado
ORDER BY receita DESC, titulo;

CREATE VIEW vw_qualidade_modelo AS
SELECT
  verificacao,
  ocorrencias,
  CASE
    WHEN ocorrencias = 0 THEN 'ok'
    WHEN verificacao = 'margem negativa' THEN 'atencao'
    ELSE 'erro'
  END AS situacao
FROM (
  SELECT 'fato sem dimensão tempo' AS verificacao, COUNT(*) AS ocorrencias
  FROM fato_venda f
  LEFT JOIN dim_tempo t ON t.sk_tempo = f.sk_tempo
  WHERE t.sk_tempo IS NULL
  UNION ALL
  SELECT 'fato sem dimensão loja', COUNT(*)
  FROM fato_venda f
  LEFT JOIN dim_loja d ON d.sk_loja = f.sk_loja
  WHERE d.sk_loja IS NULL
  UNION ALL
  SELECT 'fato sem dimensão cliente', COUNT(*)
  FROM fato_venda f
  LEFT JOIN dim_cliente d ON d.sk_cliente = f.sk_cliente
  WHERE d.sk_cliente IS NULL
  UNION ALL
  SELECT 'fato sem dimensão livro', COUNT(*)
  FROM fato_venda f
  LEFT JOIN dim_livro d ON d.sk_livro = f.sk_livro
  WHERE d.sk_livro IS NULL
  UNION ALL
  SELECT 'fato sem dimensão funcionário', COUNT(*)
  FROM fato_venda f
  LEFT JOIN dim_funcionario d ON d.sk_funcionario = f.sk_funcionario
  WHERE d.sk_funcionario IS NULL
  UNION ALL
  SELECT 'quantidade inválida', COUNT(*)
  FROM fato_venda
  WHERE quantidade <= 0
  UNION ALL
  SELECT 'valor líquido negativo', COUNT(*)
  FROM fato_venda
  WHERE valor_liquido < 0
  UNION ALL
  SELECT 'margem negativa', COUNT(*)
  FROM fato_venda
  WHERE margem < 0
  UNION ALL
  SELECT 'versão duplicada de cliente', COUNT(*)
  FROM (
    SELECT nk_cliente, versao
    FROM dim_cliente
    GROUP BY nk_cliente, versao
    HAVING COUNT(*) > 1
  )
  UNION ALL
  SELECT 'cliente sem versão vigente', COUNT(*)
  FROM (
    SELECT nk_cliente
    FROM dim_cliente
    GROUP BY nk_cliente
    HAVING SUM(vigente) <> 1
  )
);
