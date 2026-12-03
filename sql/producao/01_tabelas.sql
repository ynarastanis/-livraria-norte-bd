-- Livraria Norte — banco de PRODUÇÃO
-- Cadastro operacional da rede: lojas, catálogo, clientes, pedidos e pagamentos.
-- O modelo estrela não mora aqui. Ele fica no outro banco (homologação)
-- e é carregado pelas views de sql/producao/03_views.sql.

PRAGMA foreign_keys = ON;

CREATE TABLE contexto (
  chave TEXT PRIMARY KEY,
  valor TEXT NOT NULL
);

CREATE TABLE loja (
  id INTEGER PRIMARY KEY,
  nome TEXT NOT NULL,
  cidade TEXT NOT NULL,
  uf TEXT NOT NULL CHECK (length(uf) = 2),
  gerente TEXT
);

CREATE TABLE editora (
  id INTEGER PRIMARY KEY,
  nome TEXT NOT NULL UNIQUE
);

CREATE TABLE categoria (
  id INTEGER PRIMARY KEY,
  nome TEXT NOT NULL UNIQUE
);

CREATE TABLE livro (
  id INTEGER PRIMARY KEY,
  isbn TEXT NOT NULL UNIQUE,
  titulo TEXT NOT NULL,
  id_editora INTEGER NOT NULL REFERENCES editora (id),
  id_categoria INTEGER NOT NULL REFERENCES categoria (id),
  autor TEXT NOT NULL,
  preco_tabela REAL NOT NULL CHECK (preco_tabela >= 0),
  custo REAL NOT NULL CHECK (custo >= 0),
  ano INTEGER
);

CREATE TABLE cliente (
  id INTEGER PRIMARY KEY,
  nome TEXT NOT NULL,
  email TEXT,
  cidade TEXT NOT NULL,
  uf TEXT NOT NULL CHECK (length(uf) = 2),
  telefone TEXT,
  versao INTEGER NOT NULL DEFAULT 1,
  atualizado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- Fotografia do cliente antes de uma mudança de cidade.
-- valido_de é inclusive e valido_ate é exclusivo.
CREATE TABLE cliente_versao (
  id INTEGER PRIMARY KEY,
  id_cliente INTEGER NOT NULL REFERENCES cliente (id) ON DELETE CASCADE,
  nome TEXT NOT NULL,
  email TEXT,
  cidade TEXT NOT NULL,
  uf TEXT NOT NULL,
  telefone TEXT,
  versao INTEGER NOT NULL,
  valido_de TEXT NOT NULL,
  valido_ate TEXT NOT NULL
);

CREATE TABLE funcionario (
  id INTEGER PRIMARY KEY,
  nome TEXT NOT NULL,
  id_loja INTEGER NOT NULL REFERENCES loja (id),
  cargo TEXT NOT NULL
);

CREATE TABLE pedido (
  id INTEGER PRIMARY KEY,
  id_cliente INTEGER NOT NULL REFERENCES cliente (id),
  id_loja INTEGER NOT NULL REFERENCES loja (id),
  id_funcionario INTEGER NOT NULL REFERENCES funcionario (id),
  data_pedido TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('ABERTO', 'FATURADO', 'CANCELADO')),
  valor_total REAL NOT NULL DEFAULT 0,
  numero_nota TEXT
);

CREATE TABLE item_pedido (
  id INTEGER PRIMARY KEY,
  id_pedido INTEGER NOT NULL REFERENCES pedido (id),
  id_livro INTEGER NOT NULL REFERENCES livro (id),
  quantidade INTEGER NOT NULL CHECK (quantidade > 0),
  preco_unitario REAL NOT NULL CHECK (preco_unitario >= 0),
  desconto REAL NOT NULL DEFAULT 0 CHECK (desconto >= 0 AND desconto < 1)
);

CREATE TABLE pagamento (
  id INTEGER PRIMARY KEY,
  id_pedido INTEGER NOT NULL REFERENCES pedido (id),
  forma TEXT NOT NULL,
  valor REAL NOT NULL CHECK (valor >= 0),
  data_pagamento TEXT NOT NULL
);

CREATE TABLE auditoria (
  id INTEGER PRIMARY KEY,
  tabela TEXT NOT NULL,
  operacao TEXT NOT NULL,
  id_registro TEXT,
  dados_anteriores TEXT,
  dados_novos TEXT,
  usuario TEXT,
  ocorrido_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- Metadado da engenharia de dados: quando a homologação foi carregada.
-- Não entra no banco estrela.
CREATE TABLE controle_carga (
  id INTEGER PRIMARY KEY,
  executado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
  linhas_fato INTEGER NOT NULL,
  linhas_dim_cliente INTEGER NOT NULL,
  observacao TEXT
);

-- Contagens da homologação no momento da carga.
-- A view de qualidade compara a produção atual com esta fotografia,
-- porque uma view do SQLite não pode ler dois bancos ao mesmo tempo.
CREATE TABLE fotografia_carga (
  id INTEGER PRIMARY KEY,
  carga_id INTEGER NOT NULL REFERENCES controle_carga (id),
  verificacao TEXT NOT NULL,
  homologacao INTEGER NOT NULL
);

CREATE INDEX ix_livro_categoria ON livro (id_categoria);
CREATE INDEX ix_item_pedido ON item_pedido (id_pedido);
CREATE INDEX ix_item_livro ON item_pedido (id_livro);
CREATE INDEX ix_pedido_cliente ON pedido (id_cliente);
CREATE INDEX ix_pedido_status ON pedido (status);
CREATE INDEX ix_pagamento_pedido ON pagamento (id_pedido);
CREATE INDEX ix_cliente_versao ON cliente_versao (id_cliente, versao);

INSERT INTO contexto (chave, valor) VALUES
  ('usuario', 'sistema'),
  ('auditar', '1'),
  ('versionando', '0');
