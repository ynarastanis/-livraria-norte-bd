-- Livraria Norte — banco de produção
-- Views que ALIMENTAM a homologação e views de apoio do operacional.
-- A homologação não é editada: cada carga faz INSERT ... SELECT nestas views.

-- Chave substituta do cliente: nk * 100 + versão.
-- A versão cabe em dois dígitos; a chave é estável entre uma carga e outra.
CREATE VIEW vw_carga_dim_cliente AS
SELECT
  id_cliente * 100 + versao AS sk_cliente,
  id_cliente AS nk_cliente,
  versao,
  nome,
  cidade,
  uf,
  valido_de,
  valido_ate,
  0 AS vigente
FROM cliente_versao
UNION ALL
SELECT
  id * 100 + versao AS sk_cliente,
  id AS nk_cliente,
  versao,
  nome,
  cidade,
  uf,
  atualizado_em AS valido_de,
  NULL AS valido_ate,
  1 AS vigente
FROM cliente;

CREATE VIEW vw_carga_dim_loja AS
SELECT
  id AS sk_loja,
  id AS nk_loja,
  nome,
  cidade,
  uf,
  gerente
FROM loja;

CREATE VIEW vw_carga_dim_livro AS
SELECT
  l.id AS sk_livro,
  l.id AS nk_livro,
  l.isbn,
  l.titulo,
  l.autor,
  c.nome AS categoria,
  e.nome AS editora,
  l.preco_tabela,
  l.custo
FROM livro l
JOIN categoria c ON c.id = l.id_categoria
JOIN editora e ON e.id = l.id_editora;

CREATE VIEW vw_carga_dim_funcionario AS
SELECT
  f.id AS sk_funcionario,
  f.id AS nk_funcionario,
  f.nome,
  f.cargo,
  l.nome AS loja
FROM funcionario f
JOIN loja l ON l.id = f.id_loja;

CREATE VIEW vw_carga_dim_tempo AS
SELECT DISTINCT
  CAST(strftime('%Y%m%d', data_pedido) AS INTEGER) AS sk_tempo,
  date(data_pedido) AS data_completa,
  CAST(strftime('%Y', data_pedido) AS INTEGER) AS ano,
  CAST(((CAST(strftime('%m', data_pedido) AS INTEGER) - 1) / 3) AS INTEGER) + 1 AS trimestre,
  CAST(strftime('%m', data_pedido) AS INTEGER) AS mes,
  CASE CAST(strftime('%m', data_pedido) AS INTEGER)
    WHEN 1 THEN 'janeiro'
    WHEN 2 THEN 'fevereiro'
    WHEN 3 THEN 'março'
    WHEN 4 THEN 'abril'
    WHEN 5 THEN 'maio'
    WHEN 6 THEN 'junho'
    WHEN 7 THEN 'julho'
    WHEN 8 THEN 'agosto'
    WHEN 9 THEN 'setembro'
    WHEN 10 THEN 'outubro'
    WHEN 11 THEN 'novembro'
    ELSE 'dezembro'
  END AS nome_mes,
  CAST(strftime('%d', data_pedido) AS INTEGER) AS dia,
  CASE CAST(strftime('%w', data_pedido) AS INTEGER)
    WHEN 0 THEN 'domingo'
    WHEN 1 THEN 'segunda-feira'
    WHEN 2 THEN 'terça-feira'
    WHEN 3 THEN 'quarta-feira'
    WHEN 4 THEN 'quinta-feira'
    WHEN 5 THEN 'sexta-feira'
    ELSE 'sábado'
  END AS dia_semana,
  CASE
    WHEN CAST(strftime('%w', data_pedido) AS INTEGER) IN (0, 6) THEN 1
    ELSE 0
  END AS fim_de_semana
FROM pedido
WHERE status = 'FATURADO';

-- Só pedido faturado vira fato. A versão do cliente é a que valia na data da venda.
CREATE VIEW vw_carga_fato_venda AS
SELECT
  i.id AS sk_fato,
  i.id AS nk_item,
  CAST(strftime('%Y%m%d', p.data_pedido) AS INTEGER) AS sk_tempo,
  p.id_loja AS sk_loja,
  dc.sk_cliente AS sk_cliente,
  i.id_livro AS sk_livro,
  p.id_funcionario AS sk_funcionario,
  p.id AS numero_pedido,
  i.quantidade AS quantidade,
  ROUND(i.quantidade * i.preco_unitario, 2) AS valor_bruto,
  ROUND(i.quantidade * i.preco_unitario * i.desconto, 2) AS valor_desconto,
  ROUND(i.quantidade * l.custo, 2) AS custo_total,
  ROUND(i.quantidade * i.preco_unitario * (1.0 - i.desconto), 2) AS valor_liquido,
  ROUND(
    i.quantidade * i.preco_unitario * (1.0 - i.desconto) - i.quantidade * l.custo,
    2
  ) AS margem
FROM item_pedido i
JOIN pedido p ON p.id = i.id_pedido
JOIN livro l ON l.id = i.id_livro
JOIN vw_carga_dim_cliente dc
  ON dc.nk_cliente = p.id_cliente
 AND date(p.data_pedido) >= date(dc.valido_de)
 AND (dc.valido_ate IS NULL OR date(p.data_pedido) < date(dc.valido_ate))
WHERE p.status = 'FATURADO';

CREATE VIEW vw_pedidos_detalhados AS
SELECT
  p.id AS pedido,
  p.data_pedido AS data_pedido,
  p.status AS status,
  p.valor_total AS valor_total,
  p.numero_nota AS numero_nota,
  c.nome AS cliente,
  c.cidade AS cidade_cliente,
  l.nome AS loja,
  f.nome AS funcionario,
  (SELECT COUNT(*) FROM item_pedido i WHERE i.id_pedido = p.id) AS itens
FROM pedido p
JOIN cliente c ON c.id = p.id_cliente
JOIN loja l ON l.id = p.id_loja
JOIN funcionario f ON f.id = p.id_funcionario
ORDER BY p.data_pedido DESC, p.id DESC;

CREATE VIEW vw_itens_detalhados AS
SELECT
  i.id AS item,
  p.id AS pedido,
  p.data_pedido AS data_pedido,
  p.status AS status,
  c.nome AS cliente,
  lo.nome AS loja,
  lv.titulo AS livro,
  cat.nome AS categoria,
  i.quantidade AS quantidade,
  i.preco_unitario AS preco_unitario,
  i.desconto AS desconto,
  ROUND(i.quantidade * i.preco_unitario * (1.0 - i.desconto), 2) AS total_item
FROM item_pedido i
JOIN pedido p ON p.id = i.id_pedido
JOIN cliente c ON c.id = p.id_cliente
JOIN loja lo ON lo.id = p.id_loja
JOIN livro lv ON lv.id = i.id_livro
JOIN categoria cat ON cat.id = lv.id_categoria
ORDER BY p.data_pedido DESC, i.id DESC;

CREATE VIEW vw_qualidade_operacional AS
SELECT
  verificacao,
  ocorrencias,
  CASE WHEN ocorrencias = 0 THEN 'ok' ELSE 'atencao' END AS situacao
FROM (
  SELECT 'pedido faturado sem pagamento' AS verificacao, COUNT(*) AS ocorrencias
  FROM pedido p
  WHERE p.status = 'FATURADO'
    AND NOT EXISTS (SELECT 1 FROM pagamento g WHERE g.id_pedido = p.id)
  UNION ALL
  SELECT 'cliente sem e-mail', COUNT(*)
  FROM cliente
  WHERE email IS NULL OR trim(email) = ''
  UNION ALL
  SELECT 'pedido em aberto há mais de 30 dias', COUNT(*)
  FROM pedido
  WHERE status = 'ABERTO'
    AND date(data_pedido) < date('now', '-30 day')
  UNION ALL
  SELECT 'item com desconto acima de 40%', COUNT(*)
  FROM item_pedido
  WHERE desconto > 0.40
);

CREATE VIEW vw_ultima_carga AS
SELECT
  id,
  executado_em,
  linhas_fato,
  linhas_dim_cliente,
  observacao
FROM controle_carga
ORDER BY id DESC
LIMIT 1;

CREATE VIEW vw_qualidade_entre_bancos AS
WITH ultima AS (
  SELECT MAX(carga_id) AS carga_id FROM fotografia_carga
),
foto AS (
  SELECT f.verificacao AS verificacao, f.homologacao AS homologacao
  FROM fotografia_carga f
  JOIN ultima u ON u.carga_id = f.carga_id
)
SELECT
  foto.verificacao AS verificacao,
  CASE foto.verificacao
    WHEN 'lojas' THEN (SELECT COUNT(*) FROM loja)
    WHEN 'livros' THEN (SELECT COUNT(*) FROM livro)
    WHEN 'funcionários' THEN (SELECT COUNT(*) FROM funcionario)
    WHEN 'versões de cliente' THEN
      (SELECT COUNT(*) FROM cliente) + (SELECT COUNT(*) FROM cliente_versao)
    WHEN 'itens de pedidos faturados' THEN (
      SELECT COUNT(*)
      FROM item_pedido i
      JOIN pedido p ON p.id = i.id_pedido
      WHERE p.status = 'FATURADO'
    )
    WHEN 'datas de venda' THEN (
      SELECT COUNT(DISTINCT date(data_pedido))
      FROM pedido
      WHERE status = 'FATURADO'
    )
  END AS producao,
  foto.homologacao AS homologacao,
  (
    CASE foto.verificacao
      WHEN 'lojas' THEN (SELECT COUNT(*) FROM loja)
      WHEN 'livros' THEN (SELECT COUNT(*) FROM livro)
      WHEN 'funcionários' THEN (SELECT COUNT(*) FROM funcionario)
      WHEN 'versões de cliente' THEN
        (SELECT COUNT(*) FROM cliente) + (SELECT COUNT(*) FROM cliente_versao)
      WHEN 'itens de pedidos faturados' THEN (
        SELECT COUNT(*)
        FROM item_pedido i
        JOIN pedido p ON p.id = i.id_pedido
        WHERE p.status = 'FATURADO'
      )
      WHEN 'datas de venda' THEN (
        SELECT COUNT(DISTINCT date(data_pedido))
        FROM pedido
        WHERE status = 'FATURADO'
      )
    END
  ) - foto.homologacao AS diferenca,
  CASE
    WHEN (
      CASE foto.verificacao
        WHEN 'lojas' THEN (SELECT COUNT(*) FROM loja)
        WHEN 'livros' THEN (SELECT COUNT(*) FROM livro)
        WHEN 'funcionários' THEN (SELECT COUNT(*) FROM funcionario)
        WHEN 'versões de cliente' THEN
          (SELECT COUNT(*) FROM cliente) + (SELECT COUNT(*) FROM cliente_versao)
        WHEN 'itens de pedidos faturados' THEN (
          SELECT COUNT(*)
          FROM item_pedido i
          JOIN pedido p ON p.id = i.id_pedido
          WHERE p.status = 'FATURADO'
        )
        WHEN 'datas de venda' THEN (
          SELECT COUNT(DISTINCT date(data_pedido))
          FROM pedido
          WHERE status = 'FATURADO'
        )
      END
    ) = foto.homologacao THEN 'ok'
    ELSE 'divergente'
  END AS situacao
FROM foto;
