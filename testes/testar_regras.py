import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
os.environ["LIVRARIA_DADOS"] = tempfile.mkdtemp(prefix="livraria-bd2-")

from app import app
from livraria.banco import carregar_homologacao, conexao, inicializar
from livraria.relatorio import montar


class Regras(unittest.TestCase):
    def setUp(self):
        inicializar()

    def test_entregavel_so_tem_dimensoes_e_fatos(self):
        caminho = RAIZ / "sql" / "homologacao" / "dimensoes_e_fatos.sql"
        texto = caminho.read_text(encoding="utf-8")
        minusculo = texto.lower()
        self.assertNotIn("create view", minusculo)
        self.assertNotIn("create trigger", minusculo)
        self.assertNotIn("insert into", minusculo)
        banco = Path(os.environ["LIVRARIA_DADOS"]) / "so_estrela.db"
        conn = sqlite3.connect(banco)
        try:
            conn.executescript(texto)
            objetos = conn.execute(
                """
                SELECT type, name FROM sqlite_master
                 WHERE name NOT LIKE 'sqlite_%'
                """
            ).fetchall()
        finally:
            conn.close()
        tabelas = {nome for tipo, nome in objetos if tipo == "table"}
        self.assertEqual(
            tabelas,
            {
                "dim_tempo",
                "dim_loja",
                "dim_cliente",
                "dim_livro",
                "dim_funcionario",
                "fato_venda",
            },
        )
        self.assertTrue(all(tipo in {"table", "index"} for tipo, _nome in objetos))

    def test_homologacao_nao_tem_view_nem_trigger(self):
        with conexao() as conn:
            objetos = conn.execute(
                """
                SELECT type, name
                  FROM homologacao.sqlite_master
                 WHERE name NOT LIKE 'sqlite_%'
                """
            ).fetchall()
        tipos = {tipo for tipo, _nome in objetos}
        self.assertNotIn("trigger", tipos)
        self.assertIn("view", tipos)
        nomes = {nome for _tipo, nome in objetos}
        self.assertIn("vw_pareto_livros", nomes)
        tabelas = {nome for tipo, nome in objetos if tipo == "table"}
        self.assertEqual(len(tabelas), 6)

    def test_carga_bate_e_so_entra_faturado(self):
        with conexao() as conn:
            itens = conn.execute(
                """
                SELECT COUNT(*) AS n
                  FROM item_pedido i
                  JOIN pedido p ON p.id = i.id_pedido
                 WHERE p.status = 'FATURADO'
                """
            ).fetchone()["n"]
            fatos = conn.execute(
                "SELECT COUNT(*) AS n FROM homologacao.fato_venda"
            ).fetchone()["n"]
            self.assertEqual(itens, fatos)
            self.assertGreater(fatos, 0)
            vazados = conn.execute(
                """
                SELECT COUNT(*) AS n
                  FROM homologacao.fato_venda f
                  JOIN pedido p ON p.id = f.numero_pedido
                 WHERE p.status <> 'FATURADO'
                """
            ).fetchone()["n"]
            self.assertEqual(vazados, 0)
            divergencias = conn.execute(
                """
                SELECT COUNT(*) AS n
                  FROM vw_qualidade_entre_bancos
                 WHERE situacao <> 'ok'
                """
            ).fetchone()["n"]
            self.assertEqual(divergencias, 0)

    def test_versao_do_cliente_na_data_da_venda(self):
        with conexao() as conn:
            linhas = conn.execute(
                """
                SELECT DISTINCT p.data_pedido AS data_pedido, c.cidade AS cidade
                  FROM homologacao.fato_venda f
                  JOIN homologacao.dim_cliente c ON c.sk_cliente = f.sk_cliente
                  JOIN pedido p ON p.id = f.numero_pedido
                 WHERE p.id_cliente = 1
                 ORDER BY p.data_pedido
                """
            ).fetchall()
        self.assertEqual(
            [(linha["data_pedido"], linha["cidade"]) for linha in linhas],
            [
                ("2024-03-15", "Recife"),
                ("2025-02-10", "João Pessoa"),
                ("2026-01-20", "Olinda"),
            ],
        )

    def test_triggers_de_negocio(self):
        with conexao(usuario="Helena") as conn:
            aberto = conn.execute(
                """
                SELECT id, valor_total FROM pedido
                 WHERE status = 'ABERTO' AND id_cliente = 5 AND data_pedido = '2026-11-20'
                """
            ).fetchone()
            antes = aberto["valor_total"]
            conn.execute(
                """
                INSERT INTO item_pedido (
                  id_pedido, id_livro, quantidade, preco_unitario, desconto
                ) VALUES (?, 1, 1, 10, 0)
                """,
                (aberto["id"],),
            )
            depois = conn.execute(
                "SELECT valor_total FROM pedido WHERE id = ?", (aberto["id"],)
            ).fetchone()["valor_total"]
            self.assertAlmostEqual(depois, antes + 10, places=2)

            faturado = conn.execute(
                "SELECT id FROM pedido WHERE status = 'FATURADO' LIMIT 1"
            ).fetchone()["id"]
            with self.assertRaises(sqlite3.IntegrityError) as contexto:
                conn.execute("DELETE FROM pedido WHERE id = ?", (faturado,))
            self.assertIn("faturado", str(contexto.exception).lower())
            self.assertIsNotNone(
                conn.execute("SELECT id FROM pedido WHERE id = ?", (faturado,)).fetchone()
            )

            conn.execute("DELETE FROM pagamento WHERE id_pedido = ?", (aberto["id"],))
            conn.execute("DELETE FROM item_pedido WHERE id_pedido = ?", (aberto["id"],))
            conn.execute("DELETE FROM pedido WHERE id = ?", (aberto["id"],))
            self.assertIsNone(
                conn.execute("SELECT id FROM pedido WHERE id = ?", (aberto["id"],)).fetchone()
            )

            conn.execute("UPDATE cliente SET cidade = 'Caruaru' WHERE id = 1")
            cliente = conn.execute(
                "SELECT versao, cidade FROM cliente WHERE id = 1"
            ).fetchone()
            self.assertEqual(cliente["cidade"], "Caruaru")
            self.assertEqual(cliente["versao"], 4)
            historico = [
                linha["cidade"]
                for linha in conn.execute(
                    """
                    SELECT cidade FROM cliente_versao
                     WHERE id_cliente = 1
                     ORDER BY versao
                    """
                )
            ]
            self.assertEqual(historico, ["Recife", "João Pessoa", "Olinda"])
            operacoes = [
                linha["operacao"]
                for linha in conn.execute(
                    """
                    SELECT operacao FROM auditoria
                     WHERE tabela = 'cliente'
                     ORDER BY id
                    """
                )
            ]
            self.assertEqual(set(operacoes), {"UPDATE", "VERSAO"})
            self.assertEqual(len(operacoes), 2)
            operador = conn.execute(
                "SELECT usuario FROM auditoria WHERE operacao = 'VERSAO'"
            ).fetchone()["usuario"]
            self.assertEqual(operador, "Helena")

    def test_pareto_margem_e_qualidade(self):
        with conexao() as conn:
            classes = {
                linha["classe_abc"]
                for linha in conn.execute(
                    "SELECT classe_abc FROM homologacao.vw_pareto_livros"
                )
            }
            self.assertIn("A", classes)
            self.assertTrue("B" in classes or "C" in classes)
            ultimo = conn.execute(
                """
                SELECT percentual_acumulado
                  FROM homologacao.vw_pareto_livros
                 ORDER BY percentual_acumulado DESC
                 LIMIT 1
                """
            ).fetchone()["percentual_acumulado"]
            self.assertGreater(ultimo, 0.99)
            negativa = conn.execute(
                """
                SELECT ocorrencias FROM homologacao.vw_qualidade_modelo
                 WHERE verificacao = 'margem negativa'
                """
            ).fetchone()["ocorrencias"]
            self.assertGreater(negativa, 0)
            sem_pagamento = conn.execute(
                """
                SELECT ocorrencias FROM vw_qualidade_operacional
                 WHERE verificacao = 'pedido faturado sem pagamento'
                """
            ).fetchone()["ocorrencias"]
            self.assertEqual(sem_pagamento, 1)

    def test_divergencia_soma_ate_nova_carga(self):
        with conexao() as conn:
            pedido = conn.execute(
                "SELECT id FROM pedido WHERE status = 'FATURADO' LIMIT 1"
            ).fetchone()["id"]
            conn.execute(
                """
                INSERT INTO item_pedido (
                  id_pedido, id_livro, quantidade, preco_unitario, desconto
                ) VALUES (?, 1, 1, 20, 0)
                """,
                (pedido,),
            )
            diferenca = conn.execute(
                """
                SELECT diferenca FROM vw_qualidade_entre_bancos
                 WHERE verificacao = 'itens de pedidos faturados'
                """
            ).fetchone()["diferenca"]
            self.assertEqual(diferenca, 1)
        carregar_homologacao()
        with conexao() as conn:
            diferenca = conn.execute(
                """
                SELECT diferenca FROM vw_qualidade_entre_bancos
                 WHERE verificacao = 'itens de pedidos faturados'
                """
            ).fetchone()["diferenca"]
            self.assertEqual(diferenca, 0)

    def test_relatorio_nao_aceita_sql_injetado(self):
        sql, params, colunas = montar(
            "livro",
            ["titulo", "id; DROP TABLE livro"],
            [("titulo", "igual; drop", "x' OR '1'='1")],
            10,
        )
        self.assertEqual(colunas, ["titulo"])
        self.assertNotIn("drop", sql.lower())
        self.assertEqual(params, [10])
        with self.assertRaises(Exception):
            montar("tabela_inexistente", ["id"], [], 5)

    def test_paginas_crud_e_exportacao(self):
        app.config["TESTING"] = True
        cliente = app.test_client()
        for url in (
            "/",
            "/banco",
            "/producao",
            "/homologacao",
            "/crud",
            "/crud/livro",
            "/pesquisa",
            "/dados",
            "/auditoria",
            "/entregavel",
            "/clientes/1/versoes",
        ):
            resposta = cliente.get(url)
            self.assertEqual(resposta.status_code, 200, url)
        self.assertIn("O mapa do mangue".encode(), cliente.get("/crud/livro").data)
        self.assertIn("vw_pareto_livros".encode(), cliente.get("/dados").data)

        planilha = cliente.post(
            "/pesquisa",
            data={
                "fonte": "vw_pareto_livros",
                "campos": ["titulo", "classe_abc"],
                "acao": "xlsx",
            },
        )
        self.assertEqual(planilha.status_code, 200)
        self.assertTrue(planilha.data.startswith(b"PK"))

        csv = cliente.post(
            "/pesquisa",
            data={"fonte": "loja", "campos": ["nome", "cidade"], "acao": "csv"},
        )
        texto = csv.data.decode("utf-8-sig")
        self.assertIn(";", texto)
        self.assertIn("Norte Recife", texto)

        with conexao() as conn:
            pedido = conn.execute(
                "SELECT id FROM pedido WHERE status = 'FATURADO' LIMIT 1"
            ).fetchone()["id"]
        bloqueio = cliente.post(
            f"/crud/pedido/{pedido}/excluir", follow_redirects=True
        )
        self.assertIn("faturado".encode(), bloqueio.data)

        mudanca = cliente.post(
            "/crud/cliente/1",
            data={
                "nome": "Ana Souza",
                "email": "ana.souza@norte.example",
                "cidade": "Caruaru",
                "uf": "PE",
                "telefone": "(81) 98801-1001",
            },
            follow_redirects=True,
        )
        self.assertIn("Caruaru".encode(), mudanca.data)
        self.assertIn("Recife".encode(), mudanca.data)


if __name__ == "__main__":
    unittest.main()
