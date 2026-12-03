import os
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SQL = RAIZ / "sql"
DADOS = Path(os.environ.get("LIVRARIA_DADOS", RAIZ / "dados"))
PRODUCAO = DADOS / "producao.db"
HOMOLOG = DADOS / "homologacao.db"

_visoes_ok = False
_IDENT = re.compile(r"[a-z_]+")


def ler_sql(relativo):
    return (SQL / relativo).read_text(encoding="utf-8")


def aplicar(conn, relativo):
    try:
        conn.executescript(ler_sql(relativo))
    except sqlite3.Error as erro:
        raise RuntimeError(f"Falha ao executar {relativo}: {erro}") from erro


def abrir(anexar=True):
    DADOS.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(PRODUCAO, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if anexar and HOMOLOG.exists():
        conn.execute("ATTACH DATABASE ? AS homologacao", (HOMOLOG.as_posix(),))
    return conn


def _tem_contexto(conn):
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'contexto'"
    ).fetchone()


@contextmanager
def conexao(usuario="operador"):
    conn = abrir(True)
    try:
        if _tem_contexto(conn):
            conn.execute(
                "UPDATE contexto SET valor = ? WHERE chave = 'usuario'", (usuario,)
            )
            conn.execute("UPDATE contexto SET valor = '1' WHERE chave = 'auditar'")
            conn.execute(
                "UPDATE contexto SET valor = '0' WHERE chave = 'versionando'"
            )
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _apagar_bancos():
    for caminho in (PRODUCAO, HOMOLOG):
        if caminho.exists():
            caminho.unlink()


def _criar_producao():
    conn = sqlite3.connect(PRODUCAO)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        aplicar(conn, "producao/01_tabelas.sql")
        aplicar(conn, "producao/02_triggers.sql")
        aplicar(conn, "producao/03_views.sql")
        conn.commit()
    finally:
        conn.close()


def _criar_homolog():
    conn = sqlite3.connect(HOMOLOG)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        aplicar(conn, "homologacao/dimensoes_e_fatos.sql")
        aplicar(conn, "analitico/views.sql")
        conn.commit()
    finally:
        conn.close()


def _popular():
    from livraria.amostra import popular

    conn = abrir(anexar=False)
    try:
        conn.execute("UPDATE contexto SET valor = '0' WHERE chave = 'auditar'")
        popular(conn)
        conn.execute("UPDATE contexto SET valor = '1' WHERE chave = 'auditar'")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def inicializar():
    global _visoes_ok
    _visoes_ok = False
    DADOS.mkdir(parents=True, exist_ok=True)
    _apagar_bancos()
    try:
        _criar_producao()
        _popular()
        _criar_homolog()
        with conexao() as conn:
            aplicar(conn, "carga/carregar_homologacao.sql")
        _visoes_ok = True
    except Exception:
        _visoes_ok = False
        _apagar_bancos()
        raise


def garantir_bancos():
    global _visoes_ok
    if not PRODUCAO.exists() or not HOMOLOG.exists():
        inicializar()
        return
    if not _visoes_ok:
        conn = sqlite3.connect(HOMOLOG)
        try:
            aplicar(conn, "analitico/views.sql")
            conn.commit()
        finally:
            conn.close()
        _visoes_ok = True


def carregar_homologacao():
    with conexao() as conn:
        aplicar(conn, "carga/carregar_homologacao.sql")


def _qualificar(tabela, esquema=""):
    if not _IDENT.fullmatch(tabela):
        raise ValueError(tabela)
    if esquema:
        if not _IDENT.fullmatch(esquema):
            raise ValueError(esquema)
        return f"{esquema}.{tabela}"
    return tabela


def contar(conn, tabela, esquema=""):
    qual = _qualificar(tabela, esquema)
    return conn.execute(f"SELECT COUNT(*) AS n FROM {qual}").fetchone()["n"]


def listar_objetos(conn, origem):
    if origem == "producao":
        catalogo = "sqlite_master"
    elif origem == "homologacao":
        catalogo = "homologacao.sqlite_master"
    else:
        raise ValueError(origem)
    return conn.execute(
        f"""
        SELECT type AS tipo, name AS nome, sql AS definicao
          FROM {catalogo}
         WHERE type IN ('table', 'view', 'trigger')
           AND name NOT LIKE 'sqlite_%'
         ORDER BY CASE type WHEN 'table' THEN 1 WHEN 'view' THEN 2 ELSE 3 END, name
        """
    ).fetchall()


def obter_objeto(conn, origem, nome):
    if origem == "producao":
        catalogo = "sqlite_master"
    elif origem == "homologacao":
        catalogo = "homologacao.sqlite_master"
    else:
        raise ValueError(origem)
    if not re.fullmatch(r"[A-Za-z0-9_]+", nome):
        raise ValueError(nome)
    return conn.execute(
        f"""
        SELECT type AS tipo, name AS nome, sql AS definicao
          FROM {catalogo}
         WHERE name = ?
        """,
        (nome,),
    ).fetchone()


def traduzir_erro(erro):
    texto = str(erro)
    if "Não é permitido" in texto:
        return texto
    if "UNIQUE constraint failed" in texto:
        return "Já existe um registro com este valor único."
    if "FOREIGN KEY constraint failed" in texto:
        return "Não foi possível concluir: este registro está ligado a outros."
    if "CHECK constraint failed" in texto:
        return (
            "Algum valor não passou na regra do banco "
            "(status, desconto, quantidade, preço ou UF)."
        )
    return texto
