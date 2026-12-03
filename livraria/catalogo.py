"""Tabelas do CRUD e fontes do relatório. Os nomes saem daqui, nunca do formulário."""


def _campo(nome, rotulo, tipo, obrigatorio=False, somente_leitura=False, referencia=None, mostra=None, opcoes=None):
    campo = {
        "nome": nome,
        "rotulo": rotulo,
        "tipo": tipo,
        "obrigatorio": obrigatorio,
        "somente_leitura": somente_leitura,
    }
    if referencia:
        campo["referencia"] = referencia
        campo["mostra"] = mostra
    if opcoes:
        campo["opcoes"] = opcoes
    return campo


TABELAS = {
    "loja": {
        "rotulo": "Lojas",
        "novo": "Nova loja",
        "dica": "Cada loja da rede. A dimensão dim_loja nasce desta tabela.",
        "ordem": "nome",
        "lista": ["nome", "cidade", "uf", "gerente"],
        "campos": [
            _campo("nome", "Nome", "texto", obrigatorio=True),
            _campo("cidade", "Cidade", "texto", obrigatorio=True),
            _campo("uf", "UF", "uf", obrigatorio=True),
            _campo("gerente", "Gerente", "texto"),
        ],
    },
    "editora": {
        "rotulo": "Editoras",
        "novo": "Nova editora",
        "dica": "Editoras do catálogo. Entram na dimensão de livro.",
        "ordem": "nome",
        "lista": ["nome"],
        "campos": [_campo("nome", "Nome", "texto", obrigatorio=True)],
    },
    "categoria": {
        "rotulo": "Categorias",
        "novo": "Nova categoria",
        "dica": "Categorias usadas na margem e no Pareto.",
        "ordem": "nome",
        "lista": ["nome"],
        "campos": [_campo("nome", "Nome", "texto", obrigatorio=True)],
    },
    "livro": {
        "rotulo": "Livros",
        "novo": "Novo livro",
        "dica": "Preço e custo alimentam a margem do fato.",
        "ordem": "titulo",
        "lista": ["titulo", "autor", "id_categoria", "id_editora", "preco_tabela", "custo"],
        "campos": [
            _campo("isbn", "ISBN", "texto", obrigatorio=True),
            _campo("titulo", "Título", "texto", obrigatorio=True),
            _campo("autor", "Autor", "texto", obrigatorio=True),
            _campo("id_editora", "Editora", "fk", obrigatorio=True, referencia="editora", mostra="nome"),
            _campo("id_categoria", "Categoria", "fk", obrigatorio=True, referencia="categoria", mostra="nome"),
            _campo("preco_tabela", "Preço de tabela", "moeda", obrigatorio=True),
            _campo("custo", "Custo", "moeda", obrigatorio=True),
            _campo("ano", "Ano", "numero"),
        ],
    },
    "cliente": {
        "rotulo": "Clientes",
        "novo": "Novo cliente",
        "dica": "Se a cidade mudar, o trigger grava a versão anterior e aumenta o número da versão.",
        "ordem": "nome",
        "lista": ["nome", "cidade", "uf", "email", "versao"],
        "campos": [
            _campo("nome", "Nome", "texto", obrigatorio=True),
            _campo("email", "E-mail", "email"),
            _campo("cidade", "Cidade", "texto", obrigatorio=True),
            _campo("uf", "UF", "uf", obrigatorio=True),
            _campo("telefone", "Telefone", "texto"),
            _campo("versao", "Versão", "numero", somente_leitura=True),
            _campo("atualizado_em", "Atualizado em", "datahora", somente_leitura=True),
        ],
    },
    "funcionario": {
        "rotulo": "Funcionários",
        "novo": "Novo funcionário",
        "dica": "Quem atendeu o pedido. Vira dim_funcionario.",
        "ordem": "nome",
        "lista": ["nome", "cargo", "id_loja"],
        "campos": [
            _campo("nome", "Nome", "texto", obrigatorio=True),
            _campo("id_loja", "Loja", "fk", obrigatorio=True, referencia="loja", mostra="nome"),
            _campo("cargo", "Cargo", "texto", obrigatorio=True),
        ],
    },
    "pedido": {
        "rotulo": "Pedidos",
        "novo": "Novo pedido",
        "dica": "O total é recalculado pelos itens. Pedido faturado não pode ser excluído.",
        "ordem": "id DESC",
        "lista": ["data_pedido", "id_cliente", "id_loja", "status", "valor_total", "numero_nota"],
        "campos": [
            _campo("id_cliente", "Cliente", "fk", obrigatorio=True, referencia="cliente", mostra="nome"),
            _campo("id_loja", "Loja", "fk", obrigatorio=True, referencia="loja", mostra="nome"),
            _campo("id_funcionario", "Funcionário", "fk", obrigatorio=True, referencia="funcionario", mostra="nome"),
            _campo("data_pedido", "Data", "data", obrigatorio=True),
            _campo(
                "status",
                "Status",
                "opcoes",
                obrigatorio=True,
                opcoes=["ABERTO", "FATURADO", "CANCELADO"],
            ),
            _campo("numero_nota", "Nota fiscal", "texto"),
            _campo("valor_total", "Total", "moeda", somente_leitura=True),
        ],
    },
    "item_pedido": {
        "rotulo": "Itens de pedido",
        "novo": "Novo item",
        "dica": "Ao salvar, o trigger recalcula o total do pedido. Desconto em porcentagem.",
        "ordem": "id DESC",
        "lista": ["id_pedido", "id_livro", "quantidade", "preco_unitario", "desconto"],
        "campos": [
            _campo("id_pedido", "Pedido", "fk", obrigatorio=True, referencia="pedido", mostra="id"),
            _campo("id_livro", "Livro", "fk", obrigatorio=True, referencia="livro", mostra="titulo"),
            _campo("quantidade", "Quantidade", "numero", obrigatorio=True),
            _campo("preco_unitario", "Preço unitário", "moeda"),
            _campo("desconto", "Desconto (%)", "desconto"),
        ],
    },
    "pagamento": {
        "rotulo": "Pagamentos",
        "novo": "Novo pagamento",
        "dica": "Pedido faturado sem pagamento aparece na qualidade operacional.",
        "ordem": "id DESC",
        "lista": ["id_pedido", "forma", "valor", "data_pagamento"],
        "campos": [
            _campo("id_pedido", "Pedido", "fk", obrigatorio=True, referencia="pedido", mostra="id"),
            _campo(
                "forma",
                "Forma",
                "opcoes",
                obrigatorio=True,
                opcoes=["Pix", "Cartão", "Dinheiro"],
            ),
            _campo("valor", "Valor", "moeda", obrigatorio=True),
            _campo("data_pagamento", "Data", "data", obrigatorio=True),
        ],
    },
}


def _cols(*espec):
    return {nome: {"rotulo": rotulo, "tipo": tipo} for nome, rotulo, tipo in espec}


def _fonte(ident, grupo, rotulo, relacao, colunas, ordem=None):
    fonte = {
        "id": ident,
        "grupo": grupo,
        "rotulo": rotulo,
        "relacao": relacao,
        "colunas": colunas,
    }
    if ordem:
        fonte["ordem"] = ordem
    return fonte


def _fonte_tabela(ident, grupo=None):
    meta = TABELAS[ident]
    colunas = {"id": {"rotulo": "Código", "tipo": "numero"}}
    for campo in meta["campos"]:
        tipo = "numero" if campo["tipo"] == "fk" else campo["tipo"]
        colunas[campo["nome"]] = {"rotulo": campo["rotulo"], "tipo": tipo}
    return _fonte(ident, grupo or "Produção", meta["rotulo"], ident, colunas, meta["ordem"])


FONTES = {}
for _definicao in [
    _fonte_tabela("loja"),
    _fonte_tabela("editora"),
    _fonte_tabela("categoria"),
    _fonte_tabela("livro"),
    _fonte_tabela("cliente"),
    _fonte_tabela("funcionario"),
    _fonte_tabela("pedido"),
    _fonte_tabela("item_pedido"),
    _fonte_tabela("pagamento"),
    _fonte(
        "cliente_versao",
        "Produção",
        "Versões de cliente",
        "cliente_versao",
        _cols(
            ("id", "Código", "numero"),
            ("id_cliente", "Cliente", "numero"),
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("uf", "UF", "texto"),
            ("versao", "Versão", "numero"),
            ("valido_de", "Válido de", "data"),
            ("valido_ate", "Válido até", "data"),
        ),
        "id_cliente, versao",
    ),
    _fonte(
        "auditoria",
        "Produção",
        "Auditoria",
        "auditoria",
        _cols(
            ("id", "Código", "numero"),
            ("tabela", "Tabela", "texto"),
            ("operacao", "Operação", "texto"),
            ("id_registro", "Registro", "texto"),
            ("usuario", "Operador", "texto"),
            ("ocorrido_em", "Quando", "datahora"),
            ("dados_anteriores", "Antes", "texto"),
            ("dados_novos", "Depois", "texto"),
        ),
        "id DESC",
    ),
    _fonte(
        "vw_pedidos_detalhados",
        "Produção",
        "Pedidos com nomes",
        "vw_pedidos_detalhados",
        _cols(
            ("pedido", "Pedido", "numero"),
            ("data_pedido", "Data", "data"),
            ("status", "Status", "texto"),
            ("valor_total", "Total", "moeda"),
            ("numero_nota", "Nota", "texto"),
            ("cliente", "Cliente", "texto"),
            ("cidade_cliente", "Cidade do cliente", "texto"),
            ("loja", "Loja", "texto"),
            ("funcionario", "Funcionário", "texto"),
            ("itens", "Itens", "numero"),
        ),
    ),
    _fonte(
        "vw_itens_detalhados",
        "Produção",
        "Itens com nomes",
        "vw_itens_detalhados",
        _cols(
            ("item", "Item", "numero"),
            ("pedido", "Pedido", "numero"),
            ("data_pedido", "Data", "data"),
            ("status", "Status", "texto"),
            ("cliente", "Cliente", "texto"),
            ("loja", "Loja", "texto"),
            ("livro", "Livro", "texto"),
            ("categoria", "Categoria", "texto"),
            ("quantidade", "Quantidade", "numero"),
            ("preco_unitario", "Preço", "moeda"),
            ("desconto", "Desconto", "desconto"),
            ("total_item", "Total do item", "moeda"),
        ),
    ),
    _fonte(
        "vw_carga_dim_tempo",
        "Views de carga",
        "Carga · tempo",
        "vw_carga_dim_tempo",
        _cols(
            ("sk_tempo", "SK tempo", "numero"),
            ("data_completa", "Data", "data"),
            ("ano", "Ano", "numero"),
            ("trimestre", "Trimestre", "numero"),
            ("mes", "Mês", "numero"),
            ("nome_mes", "Nome do mês", "texto"),
            ("dia_semana", "Dia da semana", "texto"),
        ),
    ),
    _fonte(
        "vw_carga_dim_loja",
        "Views de carga",
        "Carga · loja",
        "vw_carga_dim_loja",
        _cols(
            ("sk_loja", "SK loja", "numero"),
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("uf", "UF", "texto"),
        ),
    ),
    _fonte(
        "vw_carga_dim_cliente",
        "Views de carga",
        "Carga · cliente",
        "vw_carga_dim_cliente",
        _cols(
            ("sk_cliente", "SK cliente", "numero"),
            ("nk_cliente", "Cliente", "numero"),
            ("versao", "Versão", "numero"),
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("uf", "UF", "texto"),
            ("vigente", "Vigente", "numero"),
        ),
    ),
    _fonte(
        "vw_carga_dim_livro",
        "Views de carga",
        "Carga · livro",
        "vw_carga_dim_livro",
        _cols(
            ("titulo", "Título", "texto"),
            ("autor", "Autor", "texto"),
            ("categoria", "Categoria", "texto"),
            ("editora", "Editora", "texto"),
            ("preco_tabela", "Preço", "moeda"),
            ("custo", "Custo", "moeda"),
        ),
    ),
    _fonte(
        "vw_carga_fato_venda",
        "Views de carga",
        "Carga · fato",
        "vw_carga_fato_venda",
        _cols(
            ("numero_pedido", "Pedido", "numero"),
            ("quantidade", "Quantidade", "numero"),
            ("valor_liquido", "Valor líquido", "moeda"),
            ("margem", "Margem", "moeda"),
            ("sk_cliente", "SK cliente", "numero"),
            ("sk_livro", "SK livro", "numero"),
        ),
    ),
    _fonte(
        "dim_loja",
        "Homologação",
        "dim_loja",
        "homologacao.dim_loja",
        _cols(
            ("sk_loja", "SK", "numero"),
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("uf", "UF", "texto"),
            ("gerente", "Gerente", "texto"),
        ),
    ),
    _fonte(
        "dim_cliente",
        "Homologação",
        "dim_cliente",
        "homologacao.dim_cliente",
        _cols(
            ("nk_cliente", "Cliente", "numero"),
            ("versao", "Versão", "numero"),
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("uf", "UF", "texto"),
            ("vigente", "Vigente", "numero"),
        ),
        "nk_cliente, versao",
    ),
    _fonte(
        "dim_livro",
        "Homologação",
        "dim_livro",
        "homologacao.dim_livro",
        _cols(
            ("titulo", "Título", "texto"),
            ("autor", "Autor", "texto"),
            ("categoria", "Categoria", "texto"),
            ("editora", "Editora", "texto"),
            ("preco_tabela", "Preço", "moeda"),
            ("custo", "Custo", "moeda"),
        ),
        "titulo",
    ),
    _fonte(
        "fato_venda",
        "Homologação",
        "fato_venda",
        "homologacao.fato_venda",
        _cols(
            ("numero_pedido", "Pedido", "numero"),
            ("quantidade", "Quantidade", "numero"),
            ("valor_bruto", "Valor bruto", "moeda"),
            ("valor_desconto", "Desconto", "moeda"),
            ("custo_total", "Custo", "moeda"),
            ("valor_liquido", "Valor líquido", "moeda"),
            ("margem", "Margem", "moeda"),
        ),
    ),
    _fonte(
        "vw_resumo_vendas",
        "Área de dados",
        "Resumo de vendas",
        "homologacao.vw_resumo_vendas",
        _cols(
            ("receita", "Receita", "moeda"),
            ("margem", "Margem", "moeda"),
            ("margem_percentual", "Margem %", "percentual"),
            ("pedidos", "Pedidos", "numero"),
            ("unidades", "Unidades", "numero"),
            ("itens", "Itens", "numero"),
        ),
    ),
    _fonte(
        "vw_vendas_mensais",
        "Área de dados",
        "Vendas mensais",
        "homologacao.vw_vendas_mensais",
        _cols(
            ("ano", "Ano", "numero"),
            ("nome_mes", "Mês", "texto"),
            ("receita", "Receita", "moeda"),
            ("margem", "Margem", "moeda"),
            ("pedidos", "Pedidos", "numero"),
            ("unidades", "Unidades", "numero"),
        ),
    ),
    _fonte(
        "vw_vendas_por_loja",
        "Área de dados",
        "Vendas por loja",
        "homologacao.vw_vendas_por_loja",
        _cols(
            ("loja", "Loja", "texto"),
            ("cidade", "Cidade", "texto"),
            ("uf", "UF", "texto"),
            ("receita", "Receita", "moeda"),
            ("margem", "Margem", "moeda"),
            ("pedidos", "Pedidos", "numero"),
        ),
    ),
    _fonte(
        "vw_margem_por_categoria",
        "Área de dados",
        "Margem por categoria",
        "homologacao.vw_margem_por_categoria",
        _cols(
            ("categoria", "Categoria", "texto"),
            ("receita", "Receita", "moeda"),
            ("custo", "Custo", "moeda"),
            ("margem", "Margem", "moeda"),
            ("margem_percentual", "Margem %", "percentual"),
        ),
    ),
    _fonte(
        "vw_pareto_livros",
        "Área de dados",
        "Pareto de livros",
        "homologacao.vw_pareto_livros",
        _cols(
            ("titulo", "Título", "texto"),
            ("categoria", "Categoria", "texto"),
            ("receita", "Receita", "moeda"),
            ("unidades", "Unidades", "numero"),
            ("participacao", "Participação", "percentual"),
            ("percentual_acumulado", "Acumulado", "percentual"),
            ("classe_abc", "Classe", "texto"),
        ),
    ),
    _fonte(
        "vw_qualidade_operacional",
        "Área de dados",
        "Qualidade operacional",
        "vw_qualidade_operacional",
        _cols(
            ("verificacao", "Verificação", "texto"),
            ("ocorrencias", "Ocorrências", "numero"),
            ("situacao", "Situação", "texto"),
        ),
    ),
    _fonte(
        "vw_qualidade_modelo",
        "Área de dados",
        "Qualidade do modelo",
        "homologacao.vw_qualidade_modelo",
        _cols(
            ("verificacao", "Verificação", "texto"),
            ("ocorrencias", "Ocorrências", "numero"),
            ("situacao", "Situação", "texto"),
        ),
    ),
    _fonte(
        "vw_qualidade_entre_bancos",
        "Área de dados",
        "Qualidade entre os bancos",
        "vw_qualidade_entre_bancos",
        _cols(
            ("verificacao", "Verificação", "texto"),
            ("producao", "Produção", "numero"),
            ("homologacao", "Homologação", "numero"),
            ("diferenca", "Diferença", "numero"),
            ("situacao", "Situação", "texto"),
        ),
    ),
]:
    FONTES[_definicao["id"]] = _definicao


def grupos_fontes():
    grupos = []
    for fonte in FONTES.values():
        if fonte["grupo"] not in grupos:
            grupos.append(fonte["grupo"])
    return grupos
