-- Livraria Norte — Banco de Dados II
-- Script entregável da modelagem dimensional.
-- SOMENTE dimensões e fato do banco de homologação.
--
-- Execute em um banco vazio. Este arquivo não insere dados e não cria views.
-- A alimentação é outra etapa: as views vw_carga_* do banco de produção
-- entram aqui por INSERT ... SELECT.
--
-- Grão de fato_venda: uma linha por item de pedido com status FATURADO.
-- Pedido em aberto ou cancelado permanece apenas na produção.
--
-- dim_cliente é dimensão de variação lenta (SCD tipo 2): uma linha por versão
-- do cliente. Na produção, a versão muda quando a cidade do cliente muda.

PRAGMA foreign_keys = ON;

CREATE TABLE dim_tempo (
  sk_tempo INTEGER PRIMARY KEY,
  data_completa TEXT NOT NULL UNIQUE,
  ano INTEGER NOT NULL,
  trimestre INTEGER NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
  mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12),
  nome_mes TEXT NOT NULL,
  dia INTEGER NOT NULL,
  dia_semana TEXT NOT NULL,
  fim_de_semana INTEGER NOT NULL CHECK (fim_de_semana IN (0, 1))
);

CREATE TABLE dim_loja (
  sk_loja INTEGER PRIMARY KEY,
  nk_loja INTEGER NOT NULL UNIQUE,
  nome TEXT NOT NULL,
  cidade TEXT NOT NULL,
  uf TEXT NOT NULL,
  gerente TEXT
);

CREATE TABLE dim_cliente (
  sk_cliente INTEGER PRIMARY KEY,
  nk_cliente INTEGER NOT NULL,
  versao INTEGER NOT NULL,
  nome TEXT NOT NULL,
  cidade TEXT NOT NULL,
  uf TEXT NOT NULL,
  valido_de TEXT NOT NULL,
  valido_ate TEXT,
  vigente INTEGER NOT NULL CHECK (vigente IN (0, 1)),
  UNIQUE (nk_cliente, versao)
);

CREATE TABLE dim_livro (
  sk_livro INTEGER PRIMARY KEY,
  nk_livro INTEGER NOT NULL UNIQUE,
  isbn TEXT NOT NULL,
  titulo TEXT NOT NULL,
  autor TEXT NOT NULL,
  categoria TEXT NOT NULL,
  editora TEXT NOT NULL,
  preco_tabela REAL NOT NULL,
  custo REAL NOT NULL
);

CREATE TABLE dim_funcionario (
  sk_funcionario INTEGER PRIMARY KEY,
  nk_funcionario INTEGER NOT NULL UNIQUE,
  nome TEXT NOT NULL,
  cargo TEXT NOT NULL,
  loja TEXT NOT NULL
);

CREATE TABLE fato_venda (
  sk_fato INTEGER PRIMARY KEY,
  nk_item INTEGER NOT NULL UNIQUE,
  sk_tempo INTEGER NOT NULL REFERENCES dim_tempo (sk_tempo),
  sk_loja INTEGER NOT NULL REFERENCES dim_loja (sk_loja),
  sk_cliente INTEGER NOT NULL REFERENCES dim_cliente (sk_cliente),
  sk_livro INTEGER NOT NULL REFERENCES dim_livro (sk_livro),
  sk_funcionario INTEGER NOT NULL REFERENCES dim_funcionario (sk_funcionario),
  numero_pedido INTEGER NOT NULL,
  quantidade INTEGER NOT NULL CHECK (quantidade > 0),
  valor_bruto REAL NOT NULL CHECK (valor_bruto >= 0),
  valor_desconto REAL NOT NULL CHECK (valor_desconto >= 0),
  custo_total REAL NOT NULL CHECK (custo_total >= 0),
  valor_liquido REAL NOT NULL,
  margem REAL NOT NULL
);

-- Acesso do fato até cada dimensão.
CREATE INDEX ix_fato_tempo ON fato_venda (sk_tempo);
CREATE INDEX ix_fato_loja ON fato_venda (sk_loja);
CREATE INDEX ix_fato_cliente ON fato_venda (sk_cliente);
CREATE INDEX ix_fato_livro ON fato_venda (sk_livro);
CREATE INDEX ix_fato_funcionario ON fato_venda (sk_funcionario);
