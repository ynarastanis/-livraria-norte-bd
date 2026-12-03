"""Carga de demonstração. Os triggers de total continuam ligados."""

import itertools
import random
from datetime import date, timedelta

LOJAS = [
    (1, "Norte Recife", "Recife", "PE", "Helena Duarte"),
    (2, "Norte Olinda", "Olinda", "PE", "Caio Lins"),
    (3, "Norte São Paulo", "São Paulo", "SP", "Marina Costa"),
    (4, "Norte Rio", "Rio de Janeiro", "RJ", "Paulo Ribeiro"),
    (5, "Norte BH", "Belo Horizonte", "MG", "Lívia Martins"),
    (6, "Norte Curitiba", "Curitiba", "PR", "André Pacheco"),
]

EDITORAS = [
    (1, "Norte Editorial"),
    (2, "Atlântico Livros"),
    (3, "Serra Azul"),
    (4, "Farol Didáticos"),
]

CATEGORIAS = [
    (1, "Romance"),
    (2, "Técnico"),
    (3, "Infantil"),
    (4, "Negócios"),
    (5, "Poesia"),
    (6, "Quadrinhos"),
    (7, "Culinária"),
]

# id, isbn, titulo, editora, categoria, autor, preco, custo, ano, peso de venda
LIVROS = [
    (1, "978-65-0101-0001-1", "O mapa do mangue", 1, 1, "Irene Vasconcelos", 64.90, 28.00, 2019, 40),
    (2, "978-65-0101-0002-8", "Maré de verão", 2, 1, "Irene Vasconcelos", 49.90, 22.00, 2021, 3),
    (3, "978-65-0101-0003-5", "SQL sem mistério", 4, 2, "Heitor Campos", 89.00, 36.00, 2023, 32),
    (4, "978-65-0101-0004-2", "Janelas do Recife", 3, 1, "Leda Farias", 42.00, 18.00, 2018, 2),
    (5, "978-65-0101-0005-9", "O guarda-chuva azul", 1, 3, "Nara Bentes", 36.00, 15.00, 2020, 4),
    (6, "978-65-0101-0006-6", "Contas da padaria", 4, 4, "Rui Tavares", 72.00, 30.00, 2022, 3),
    (7, "978-65-0101-0007-3", "Poemas de bolso", 3, 5, "Clara Mendonça", 32.00, 12.00, 2017, 2),
    (8, "978-65-0101-0008-0", "Receitas da feira", 2, 7, "Dona Lita", 54.00, 22.00, 2016, 26),
    (9, "978-65-0101-0009-7", "Banco de dados em histórias", 4, 2, "Heitor Campos", 96.00, 40.00, 2024, 5),
    (10, "978-65-0101-0010-3", "O bonde de Olinda", 3, 1, "Leda Farias", 45.00, 19.00, 2022, 3),
    (11, "978-65-0101-0011-0", "Caderno de campo", 1, 2, "Heitor Campos", 39.90, 58.00, 2025, 8),
    (12, "978-65-0101-0012-7", "Quadrinhos do cais", 2, 6, "Beto Lira", 38.00, 16.00, 2021, 3),
    (13, "978-65-0101-0013-4", "A loja da esquina", 1, 4, "Rui Tavares", 68.00, 27.00, 2019, 2),
    (14, "978-65-0101-0014-1", "Números que contam", 4, 2, "Heitor Campos", 110.00, 46.00, 2020, 2),
    (15, "978-65-0101-0015-8", "Histórias de calçada", 3, 3, "Nara Bentes", 34.00, 14.00, 2023, 2),
    (16, "978-65-0101-0016-5", "Manual do estoque", 4, 4, "Rui Tavares", 80.00, 33.00, 2018, 2),
]

FUNCIONARIOS = [
    (1, "Rita Melo", 1, "Vendedora"),
    (2, "Caio Lins", 2, "Gerente"),
    (3, "Marina Costa", 3, "Gerente"),
    (4, "Paulo Ribeiro", 4, "Vendedor"),
    (5, "Lívia Martins", 5, "Gerente"),
    (6, "André Pacheco", 6, "Gerente"),
    (7, "Davi Nunes", 1, "Caixa"),
    (8, "Sofia Klein", 3, "Vendedora"),
]

# id, nome, email, cidade, uf, telefone, versao, atualizado_em
CLIENTES = [
    (1, "Ana Souza", "ana.souza@norte.example", "Olinda", "PE", "(81) 98801-1001", 3, "2025-11-01"),
    (2, "Bruno Lima", "bruno.lima@norte.example", "Recife", "PE", "(71) 98802-2002", 2, "2025-03-01"),
    (3, "Clara Nunes", None, "São Paulo", "SP", "(11) 98803-3003", 1, "2023-01-01"),
    (4, "Diego Alves", "diego.alves@norte.example", "Rio de Janeiro", "RJ", "(21) 98804-4004", 1, "2023-01-01"),
    (5, "Elena Prado", "elena.prado@norte.example", "Belo Horizonte", "MG", "(31) 98805-5005", 1, "2023-01-01"),
    (6, "Fabio Torres", None, "Curitiba", "PR", "(41) 98806-6006", 1, "2023-01-01"),
    (7, "Helena Dias", "helena.dias@norte.example", "Recife", "PE", "(81) 98807-7007", 1, "2023-01-01"),
    (8, "Igor Santos", "igor.santos@norte.example", "Olinda", "PE", "(81) 98808-8008", 1, "2023-01-01"),
    (9, "Júlia Ferraz", "julia.ferraz@norte.example", "São Paulo", "SP", "(11) 98809-9009", 1, "2023-01-01"),
    (10, "Marcos Pires", "marcos.pires@norte.example", "Salvador", "BA", "(71) 98810-1010", 1, "2023-01-01"),
    (11, "Nina Rocha", "nina.rocha@norte.example", "Fortaleza", "CE", "(85) 98811-1111", 1, "2023-01-01"),
    (12, "Otávio Cruz", "otavio.cruz@norte.example", "Porto Alegre", "RS", "(51) 98812-1212", 1, "2023-01-01"),
]

# Histórico anterior à cidade atual. valido_ate é exclusivo.
VERSOES = [
    (1, "Ana Souza", "ana.souza@norte.example", "Recife", "PE", "(81) 98801-1001", 1, "2023-01-01", "2024-08-01"),
    (1, "Ana Souza", "ana.souza@norte.example", "João Pessoa", "PB", "(81) 98801-1001", 2, "2024-08-01", "2025-11-01"),
    (2, "Bruno Lima", "bruno.lima@norte.example", "Salvador", "BA", "(71) 98802-2002", 1, "2023-01-01", "2025-03-01"),
]

# cliente, data, loja, funcionario, status, pagar, itens (livro, qtd, desconto)
PEDIDOS_FIXOS = [
    (1, "2024-03-15", 1, 1, "FATURADO", True, [(1, 2, 0), (5, 1, 0)]),
    (1, "2025-02-10", 1, 7, "FATURADO", True, [(3, 1, 0.10), (8, 2, 0)]),
    (1, "2026-01-20", 2, 2, "FATURADO", True, [(1, 1, 0), (10, 1, 0)]),
    (2, "2024-06-01", 1, 1, "FATURADO", True, [(8, 1, 0), (12, 1, 0)]),
    (2, "2025-09-12", 1, 7, "FATURADO", True, [(3, 2, 0)]),
    (4, "2025-05-05", 4, 4, "FATURADO", False, [(14, 1, 0.50), (11, 1, 0)]),
    (5, "2026-11-20", 5, 5, "ABERTO", False, [(2, 1, 0)]),
    (7, "2024-07-18", 3, 3, "ABERTO", False, [(5, 1, 0)]),
    (6, "2024-04-02", 6, 6, "CANCELADO", False, [(7, 1, 0)]),
]

FUNCIONARIOS_DA_LOJA = {
    1: [1, 7],
    2: [2],
    3: [3, 8],
    4: [4],
    5: [5],
    6: [6],
}

PRECOS = {livro[0]: livro[6] for livro in LIVROS}


def popular(conn):
    for linha in LOJAS:
        conn.execute(
            "INSERT INTO loja (id, nome, cidade, uf, gerente) VALUES (?, ?, ?, ?, ?)",
            linha,
        )
    for linha in EDITORAS:
        conn.execute("INSERT INTO editora (id, nome) VALUES (?, ?)", linha)
    for linha in CATEGORIAS:
        conn.execute("INSERT INTO categoria (id, nome) VALUES (?, ?)", linha)
    for livro in LIVROS:
        conn.execute(
            """
            INSERT INTO livro (
              id, isbn, titulo, id_editora, id_categoria, autor, preco_tabela, custo, ano
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            livro[:9],
        )
    for linha in FUNCIONARIOS:
        conn.execute(
            "INSERT INTO funcionario (id, nome, id_loja, cargo) VALUES (?, ?, ?, ?)",
            linha,
        )
    for linha in CLIENTES:
        conn.execute(
            """
            INSERT INTO cliente (
              id, nome, email, cidade, uf, telefone, versao, atualizado_em
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            linha,
        )
    for linha in VERSOES:
        conn.execute(
            """
            INSERT INTO cliente_versao (
              id_cliente, nome, email, cidade, uf, telefone, versao, valido_de, valido_ate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            linha,
        )

    formas = itertools.cycle(["Pix", "Cartão", "Dinheiro"])
    for pedido in PEDIDOS_FIXOS:
        _pedido(conn, *pedido, formas)

    rng = random.Random(42)
    inicio = date(2024, 2, 1)
    span = (date(2026, 11, 15) - inicio).days
    ids = [livro[0] for livro in LIVROS]
    pesos = [livro[9] for livro in LIVROS]
    for _ in range(24):
        dia = inicio + timedelta(days=rng.randrange(span + 1))
        sorte = rng.random()
        if sorte < 0.14:
            status = "ABERTO"
        elif sorte < 0.20:
            status = "CANCELADO"
        else:
            status = "FATURADO"
        loja = rng.randint(1, 6)
        funcionario = rng.choice(FUNCIONARIOS_DA_LOJA[loja])
        cliente = rng.choice(list(range(3, 13)))
        itens = []
        usados = set()
        for _item in range(rng.randint(1, 3)):
            livro = rng.choices(ids, weights=pesos, k=1)[0]
            if livro in usados:
                continue
            usados.add(livro)
            desconto = 0.10 if rng.random() < 0.22 else 0
            itens.append((livro, rng.randint(1, 3), desconto))
        if not itens:
            itens.append((1, 1, 0))
        _pedido(
            conn,
            cliente,
            dia.isoformat(),
            loja,
            funcionario,
            status,
            status == "FATURADO",
            itens,
            formas,
        )


def _pedido(conn, cliente, data, loja, funcionario, status, pagar, itens, formas):
    cur = conn.execute(
        """
        INSERT INTO pedido (
          id_cliente, id_loja, id_funcionario, data_pedido, status, numero_nota
        ) VALUES (?, ?, ?, ?, ?, NULL)
        """,
        (cliente, loja, funcionario, data, status),
    )
    pedido_id = cur.lastrowid
    for livro_id, quantidade, desconto in itens:
        conn.execute(
            """
            INSERT INTO item_pedido (
              id_pedido, id_livro, quantidade, preco_unitario, desconto
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (pedido_id, livro_id, quantidade, PRECOS[livro_id], desconto),
        )
    if status != "FATURADO":
        return
    conn.execute(
        "UPDATE pedido SET numero_nota = ? WHERE id = ?",
        (f"NF-{data[:4]}-{pedido_id:04d}", pedido_id),
    )
    if not pagar:
        return
    total = conn.execute(
        "SELECT valor_total FROM pedido WHERE id = ?", (pedido_id,)
    ).fetchone()[0]
    conn.execute(
        """
        INSERT INTO pagamento (id_pedido, forma, valor, data_pagamento)
        VALUES (?, ?, ?, ?)
        """,
        (pedido_id, next(formas), total, data),
    )
