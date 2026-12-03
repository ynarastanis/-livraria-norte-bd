-- Livraria Norte — banco de produção
-- Triggers. Este é o segundo assunto obrigatório da disciplina, ao lado das views.
--
-- 1. Auditoria de inclusões, alterações e exclusões.
-- 2. Recálculo de pedido.valor_total a partir dos itens.
-- 3. Bloqueio da exclusão de pedido FATURADO.
-- 4. Versionamento do cliente quando a cidade muda.

-- ---------------------------------------------------------------------------
-- 1. Auditoria
-- O flag contexto.auditar permite a carga inicial ficar em silêncio.
-- O flag contexto.versionando evita auditar o UPDATE interno da versão.
-- ---------------------------------------------------------------------------
CREATE TRIGGER trg_aud_loja_ins
AFTER INSERT ON loja
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'loja', 'INSERT', NEW.id,
    NULL, json_object('nome', NEW.nome, 'cidade', NEW.cidade, 'uf', NEW.uf, 'gerente', NEW.gerente), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_loja_upd
AFTER UPDATE ON loja
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'loja', 'UPDATE', NEW.id,
    json_object('nome', OLD.nome, 'cidade', OLD.cidade, 'uf', OLD.uf, 'gerente', OLD.gerente), json_object('nome', NEW.nome, 'cidade', NEW.cidade, 'uf', NEW.uf, 'gerente', NEW.gerente), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_loja_del
AFTER DELETE ON loja
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'loja', 'DELETE', OLD.id,
    json_object('nome', OLD.nome, 'cidade', OLD.cidade, 'uf', OLD.uf, 'gerente', OLD.gerente), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_editora_ins
AFTER INSERT ON editora
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'editora', 'INSERT', NEW.id,
    NULL, json_object('nome', NEW.nome), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_editora_upd
AFTER UPDATE ON editora
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'editora', 'UPDATE', NEW.id,
    json_object('nome', OLD.nome), json_object('nome', NEW.nome), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_editora_del
AFTER DELETE ON editora
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'editora', 'DELETE', OLD.id,
    json_object('nome', OLD.nome), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_categoria_ins
AFTER INSERT ON categoria
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'categoria', 'INSERT', NEW.id,
    NULL, json_object('nome', NEW.nome), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_categoria_upd
AFTER UPDATE ON categoria
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'categoria', 'UPDATE', NEW.id,
    json_object('nome', OLD.nome), json_object('nome', NEW.nome), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_categoria_del
AFTER DELETE ON categoria
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'categoria', 'DELETE', OLD.id,
    json_object('nome', OLD.nome), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_livro_ins
AFTER INSERT ON livro
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'livro', 'INSERT', NEW.id,
    NULL, json_object('isbn', NEW.isbn, 'titulo', NEW.titulo, 'autor', NEW.autor, 'preco_tabela', NEW.preco_tabela, 'custo', NEW.custo), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_livro_upd
AFTER UPDATE ON livro
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'livro', 'UPDATE', NEW.id,
    json_object('isbn', OLD.isbn, 'titulo', OLD.titulo, 'autor', OLD.autor, 'preco_tabela', OLD.preco_tabela, 'custo', OLD.custo), json_object('isbn', NEW.isbn, 'titulo', NEW.titulo, 'autor', NEW.autor, 'preco_tabela', NEW.preco_tabela, 'custo', NEW.custo), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_livro_del
AFTER DELETE ON livro
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'livro', 'DELETE', OLD.id,
    json_object('isbn', OLD.isbn, 'titulo', OLD.titulo, 'autor', OLD.autor, 'preco_tabela', OLD.preco_tabela, 'custo', OLD.custo), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_cliente_ins
AFTER INSERT ON cliente
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'cliente', 'INSERT', NEW.id,
    NULL, json_object('nome', NEW.nome, 'email', NEW.email, 'cidade', NEW.cidade, 'uf', NEW.uf, 'telefone', NEW.telefone, 'versao', NEW.versao), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_cliente_upd
AFTER UPDATE ON cliente
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'cliente', 'UPDATE', NEW.id,
    json_object('nome', OLD.nome, 'email', OLD.email, 'cidade', OLD.cidade, 'uf', OLD.uf, 'telefone', OLD.telefone, 'versao', OLD.versao), json_object('nome', NEW.nome, 'email', NEW.email, 'cidade', NEW.cidade, 'uf', NEW.uf, 'telefone', NEW.telefone, 'versao', NEW.versao), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_cliente_del
AFTER DELETE ON cliente
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'cliente', 'DELETE', OLD.id,
    json_object('nome', OLD.nome, 'email', OLD.email, 'cidade', OLD.cidade, 'uf', OLD.uf, 'telefone', OLD.telefone, 'versao', OLD.versao), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_funcionario_ins
AFTER INSERT ON funcionario
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'funcionario', 'INSERT', NEW.id,
    NULL, json_object('nome', NEW.nome, 'id_loja', NEW.id_loja, 'cargo', NEW.cargo), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_funcionario_upd
AFTER UPDATE ON funcionario
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'funcionario', 'UPDATE', NEW.id,
    json_object('nome', OLD.nome, 'id_loja', OLD.id_loja, 'cargo', OLD.cargo), json_object('nome', NEW.nome, 'id_loja', NEW.id_loja, 'cargo', NEW.cargo), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_funcionario_del
AFTER DELETE ON funcionario
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'funcionario', 'DELETE', OLD.id,
    json_object('nome', OLD.nome, 'id_loja', OLD.id_loja, 'cargo', OLD.cargo), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_pedido_ins
AFTER INSERT ON pedido
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'pedido', 'INSERT', NEW.id,
    NULL, json_object('id_cliente', NEW.id_cliente, 'id_loja', NEW.id_loja, 'id_funcionario', NEW.id_funcionario, 'data_pedido', NEW.data_pedido, 'status', NEW.status, 'valor_total', NEW.valor_total, 'numero_nota', NEW.numero_nota), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_pedido_upd
AFTER UPDATE ON pedido
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'pedido', 'UPDATE', NEW.id,
    json_object('id_cliente', OLD.id_cliente, 'id_loja', OLD.id_loja, 'id_funcionario', OLD.id_funcionario, 'data_pedido', OLD.data_pedido, 'status', OLD.status, 'valor_total', OLD.valor_total, 'numero_nota', OLD.numero_nota), json_object('id_cliente', NEW.id_cliente, 'id_loja', NEW.id_loja, 'id_funcionario', NEW.id_funcionario, 'data_pedido', NEW.data_pedido, 'status', NEW.status, 'valor_total', NEW.valor_total, 'numero_nota', NEW.numero_nota), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_pedido_del
AFTER DELETE ON pedido
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'pedido', 'DELETE', OLD.id,
    json_object('id_cliente', OLD.id_cliente, 'id_loja', OLD.id_loja, 'id_funcionario', OLD.id_funcionario, 'data_pedido', OLD.data_pedido, 'status', OLD.status, 'valor_total', OLD.valor_total, 'numero_nota', OLD.numero_nota), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_item_pedido_ins
AFTER INSERT ON item_pedido
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'item_pedido', 'INSERT', NEW.id,
    NULL, json_object('id_pedido', NEW.id_pedido, 'id_livro', NEW.id_livro, 'quantidade', NEW.quantidade, 'preco_unitario', NEW.preco_unitario, 'desconto', NEW.desconto), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_item_pedido_upd
AFTER UPDATE ON item_pedido
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'item_pedido', 'UPDATE', NEW.id,
    json_object('id_pedido', OLD.id_pedido, 'id_livro', OLD.id_livro, 'quantidade', OLD.quantidade, 'preco_unitario', OLD.preco_unitario, 'desconto', OLD.desconto), json_object('id_pedido', NEW.id_pedido, 'id_livro', NEW.id_livro, 'quantidade', NEW.quantidade, 'preco_unitario', NEW.preco_unitario, 'desconto', NEW.desconto), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_item_pedido_del
AFTER DELETE ON item_pedido
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'item_pedido', 'DELETE', OLD.id,
    json_object('id_pedido', OLD.id_pedido, 'id_livro', OLD.id_livro, 'quantidade', OLD.quantidade, 'preco_unitario', OLD.preco_unitario, 'desconto', OLD.desconto), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_pagamento_ins
AFTER INSERT ON pagamento
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'pagamento', 'INSERT', NEW.id,
    NULL, json_object('id_pedido', NEW.id_pedido, 'forma', NEW.forma, 'valor', NEW.valor, 'data_pagamento', NEW.data_pagamento), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_pagamento_upd
AFTER UPDATE ON pagamento
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'pagamento', 'UPDATE', NEW.id,
    json_object('id_pedido', OLD.id_pedido, 'forma', OLD.forma, 'valor', OLD.valor, 'data_pagamento', OLD.data_pagamento), json_object('id_pedido', NEW.id_pedido, 'forma', NEW.forma, 'valor', NEW.valor, 'data_pagamento', NEW.data_pagamento), COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;
CREATE TRIGGER trg_aud_pagamento_del
AFTER DELETE ON pagamento
WHEN COALESCE((SELECT valor FROM contexto WHERE chave = 'auditar'), '1') = '1'
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  INSERT INTO auditoria (tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario)
  VALUES (
    'pagamento', 'DELETE', OLD.id,
    json_object('id_pedido', OLD.id_pedido, 'forma', OLD.forma, 'valor', OLD.valor, 'data_pagamento', OLD.data_pagamento), NULL, COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );
END;

-- ---------------------------------------------------------------------------
-- 2. O total do pedido não é digitado. Ele nasce dos itens.
-- ---------------------------------------------------------------------------
CREATE TRIGGER trg_item_recalcula_ins
AFTER INSERT ON item_pedido
BEGIN
  UPDATE pedido
     SET valor_total = ROUND(COALESCE((
           SELECT SUM(quantidade * preco_unitario * (1.0 - desconto))
             FROM item_pedido
            WHERE id_pedido = NEW.id_pedido
         ), 0), 2)
   WHERE id = NEW.id_pedido;
END;

CREATE TRIGGER trg_item_recalcula_upd
AFTER UPDATE ON item_pedido
BEGIN
  UPDATE pedido
     SET valor_total = ROUND(COALESCE((
           SELECT SUM(quantidade * preco_unitario * (1.0 - desconto))
             FROM item_pedido
            WHERE id_pedido = NEW.id_pedido
         ), 0), 2)
   WHERE id = NEW.id_pedido;

  UPDATE pedido
     SET valor_total = ROUND(COALESCE((
           SELECT SUM(quantidade * preco_unitario * (1.0 - desconto))
             FROM item_pedido
            WHERE id_pedido = OLD.id_pedido
         ), 0), 2)
   WHERE id = OLD.id_pedido
     AND OLD.id_pedido <> NEW.id_pedido;
END;

CREATE TRIGGER trg_item_recalcula_del
AFTER DELETE ON item_pedido
BEGIN
  UPDATE pedido
     SET valor_total = ROUND(COALESCE((
           SELECT SUM(quantidade * preco_unitario * (1.0 - desconto))
             FROM item_pedido
            WHERE id_pedido = OLD.id_pedido
         ), 0), 2)
   WHERE id = OLD.id_pedido;
END;

-- ---------------------------------------------------------------------------
-- 3. Pedido faturado não sai do banco.
-- ---------------------------------------------------------------------------
CREATE TRIGGER trg_pedido_impede_exclusao_faturado
BEFORE DELETE ON pedido
WHEN OLD.status = 'FATURADO'
BEGIN
  SELECT RAISE(
    ABORT,
    'Não é permitido excluir o pedido ' || OLD.id || ' porque ele já foi faturado.'
  );
END;

-- ---------------------------------------------------------------------------
-- 4. Mudou a cidade: a linha atual segue o cliente e a anterior vai para
--    cliente_versao. dim_cliente, na homologação, usa esse histórico (SCD tipo 2).
-- ---------------------------------------------------------------------------
CREATE TRIGGER trg_cliente_versiona_cidade
AFTER UPDATE OF cidade ON cliente
WHEN NEW.cidade <> OLD.cidade
 AND COALESCE((SELECT valor FROM contexto WHERE chave = 'versionando'), '0') = '0'
BEGIN
  UPDATE contexto SET valor = '1' WHERE chave = 'versionando';

  INSERT INTO cliente_versao (
    id_cliente, nome, email, cidade, uf, telefone, versao, valido_de, valido_ate
  )
  VALUES (
    OLD.id, OLD.nome, OLD.email, OLD.cidade, OLD.uf, OLD.telefone, OLD.versao,
    OLD.atualizado_em, datetime('now', 'localtime')
  );

  INSERT INTO auditoria (
    tabela, operacao, id_registro, dados_anteriores, dados_novos, usuario
  )
  VALUES (
    'cliente', 'VERSAO', OLD.id,
    json_object('versao', OLD.versao, 'cidade', OLD.cidade, 'uf', OLD.uf, 'nome', OLD.nome),
    json_object('versao', OLD.versao + 1, 'cidade', NEW.cidade, 'uf', NEW.uf, 'nome', NEW.nome),
    COALESCE((SELECT valor FROM contexto WHERE chave = 'usuario'), 'sistema')
  );

  UPDATE cliente
     SET versao = OLD.versao + 1,
         atualizado_em = datetime('now', 'localtime')
   WHERE id = OLD.id;

  UPDATE contexto SET valor = '0' WHERE chave = 'versionando';
END;
