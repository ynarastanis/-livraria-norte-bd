-- Carga da homologação a partir das views de produção.
-- Conexão: banco de produção, com o banco de homologação anexado como "homologacao".
-- A operação troca o conteúdo do modelo estrela inteiro.

BEGIN TRANSACTION;

DELETE FROM homologacao.fato_venda;
DELETE FROM homologacao.dim_cliente;
DELETE FROM homologacao.dim_livro;
DELETE FROM homologacao.dim_funcionario;
DELETE FROM homologacao.dim_loja;
DELETE FROM homologacao.dim_tempo;

INSERT INTO homologacao.dim_tempo (
  sk_tempo, data_completa, ano, trimestre, mes, nome_mes, dia, dia_semana, fim_de_semana
)
SELECT
  sk_tempo, data_completa, ano, trimestre, mes, nome_mes, dia, dia_semana, fim_de_semana
FROM vw_carga_dim_tempo;

INSERT INTO homologacao.dim_loja (
  sk_loja, nk_loja, nome, cidade, uf, gerente
)
SELECT sk_loja, nk_loja, nome, cidade, uf, gerente
FROM vw_carga_dim_loja;

INSERT INTO homologacao.dim_cliente (
  sk_cliente, nk_cliente, versao, nome, cidade, uf, valido_de, valido_ate, vigente
)
SELECT sk_cliente, nk_cliente, versao, nome, cidade, uf, valido_de, valido_ate, vigente
FROM vw_carga_dim_cliente;

INSERT INTO homologacao.dim_livro (
  sk_livro, nk_livro, isbn, titulo, autor, categoria, editora, preco_tabela, custo
)
SELECT sk_livro, nk_livro, isbn, titulo, autor, categoria, editora, preco_tabela, custo
FROM vw_carga_dim_livro;

INSERT INTO homologacao.dim_funcionario (
  sk_funcionario, nk_funcionario, nome, cargo, loja
)
SELECT sk_funcionario, nk_funcionario, nome, cargo, loja
FROM vw_carga_dim_funcionario;

INSERT INTO homologacao.fato_venda (
  sk_fato, nk_item, sk_tempo, sk_loja, sk_cliente, sk_livro, sk_funcionario,
  numero_pedido, quantidade, valor_bruto, valor_desconto, custo_total,
  valor_liquido, margem
)
SELECT
  sk_fato, nk_item, sk_tempo, sk_loja, sk_cliente, sk_livro, sk_funcionario,
  numero_pedido, quantidade, valor_bruto, valor_desconto, custo_total,
  valor_liquido, margem
FROM vw_carga_fato_venda;

INSERT INTO controle_carga (linhas_fato, linhas_dim_cliente, observacao)
SELECT
  (SELECT COUNT(*) FROM homologacao.fato_venda),
  (SELECT COUNT(*) FROM homologacao.dim_cliente),
  'Carga a partir das views vw_carga_* do banco de produção';

INSERT INTO fotografia_carga (carga_id, verificacao, homologacao)
SELECT c.id, x.verificacao, x.homologacao
FROM controle_carga c
JOIN (
  SELECT 'lojas' AS verificacao, COUNT(*) AS homologacao FROM homologacao.dim_loja
  UNION ALL
  SELECT 'livros', COUNT(*) FROM homologacao.dim_livro
  UNION ALL
  SELECT 'funcionários', COUNT(*) FROM homologacao.dim_funcionario
  UNION ALL
  SELECT 'versões de cliente', COUNT(*) FROM homologacao.dim_cliente
  UNION ALL
  SELECT 'itens de pedidos faturados', COUNT(*) FROM homologacao.fato_venda
  UNION ALL
  SELECT 'datas de venda', COUNT(*) FROM homologacao.dim_tempo
) AS x
WHERE c.id = (SELECT MAX(id) FROM controle_carga);

COMMIT;
