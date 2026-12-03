import os
import re
import sqlite3
from collections import Counter
from datetime import date

from flask import (
    Flask,
    Response,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from livraria.banco import (
    RAIZ,
    carregar_homologacao,
    conexao,
    contar,
    garantir_bancos,
    inicializar,
    listar_objetos,
    obter_objeto,
    traduzir_erro,
)
from livraria.catalogo import FONTES, TABELAS, grupos_fontes
from livraria.relatorio import FonteInvalida, gerar_csv, gerar_excel, montar

app = Flask(__name__)
app.secret_key = "livraria-norte-bd2"

_IDENT = re.compile(r"[a-z_]+")
LIMITE_TELA = 200
LIMITE_ARQUIVO = 5000


def bd():
    return conexao(usuario=session.get("operador", "operador"))


@app.before_request
def preparar():
    garantir_bancos()


@app.template_filter("moeda")
def filtro_moeda(valor):
    if valor is None or valor == "":
        return "—"
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return valor
    texto = f"{numero:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


@app.template_filter("pct")
def filtro_pct(valor):
    if valor is None or valor == "":
        return "—"
    try:
        numero = float(valor) * 100
    except (TypeError, ValueError):
        return valor
    return f"{numero:.1f}%".replace(".", ",")


@app.template_filter("desconto")
def filtro_desconto(valor):
    if valor is None or valor == "":
        return "—"
    try:
        numero = float(valor) * 100
    except (TypeError, ValueError):
        return valor
    if numero == int(numero):
        return f"{int(numero)}%"
    return f"{numero:.1f}%".replace(".", ",")


@app.template_filter("data_br")
def filtro_data(valor):
    if not valor:
        return "—"
    texto = str(valor)
    if len(texto) >= 10 and texto[4] == "-" and texto[7] == "-":
        dia = f"{texto[8:10]}/{texto[5:7]}/{texto[0:4]}"
        hora = texto[11:16] if len(texto) >= 16 else ""
        return f"{dia} {hora}".strip()
    return texto


@app.template_filter("limpo")
def filtro_limpo(valor):
    if valor is None or valor == "":
        return "—"
    return valor


@app.get("/")
def inicio():
    with bd() as conn:
        panorama = {
            "tabelas": _contar_objetos(conn, "producao", "table"),
            "triggers": _contar_objetos(conn, "producao", "trigger"),
            "views": _contar_objetos(conn, "producao", "view"),
            "estrelas": _contar_objetos(conn, "homologacao", "table"),
            "pedidos": contar(conn, "pedido"),
            "fatos": contar(conn, "fato_venda", "homologacao"),
        }
        ultima = conn.execute("SELECT * FROM vw_ultima_carga").fetchone()
    return render_template("inicio.html", panorama=panorama, ultima=ultima)


@app.get("/banco")
def banco():
    with bd() as conn:
        producao = _agrupar(listar_objetos(conn, "producao"))
        homologacao = _agrupar(listar_objetos(conn, "homologacao"))
    return render_template(
        "banco.html", producao=producao, homologacao=homologacao
    )


@app.get("/banco/<origem>/<nome>")
def objeto(origem, nome):
    if origem not in {"producao", "homologacao"} or not re.fullmatch(r"[A-Za-z0-9_]+", nome):
        abort(404)
    with bd() as conn:
        item = obter_objeto(conn, origem, nome)
    if item is None:
        abort(404)
    return render_template("objeto.html", origem=origem, item=item)


@app.get("/entregavel")
def entregavel():
    texto = (RAIZ / "sql" / "homologacao" / "dimensoes_e_fatos.sql").read_text(encoding="utf-8")
    return render_template("entregavel.html", texto=texto)


@app.get("/producao")
def producao():
    with bd() as conn:
        cartoes = []
        for nome, meta in TABELAS.items():
            cartoes.append({**meta, "nome": nome, "total": contar(conn, nome)})
    return render_template("producao.html", cartoes=cartoes)


@app.get("/homologacao")
def homologacao():
    nomes = [
        "dim_tempo",
        "dim_loja",
        "dim_cliente",
        "dim_livro",
        "dim_funcionario",
        "fato_venda",
    ]
    with bd() as conn:
        contagens = {nome: contar(conn, nome, "homologacao") for nome in nomes}
        ultima = conn.execute("SELECT * FROM vw_ultima_carga").fetchone()
        qualidade = conn.execute(
            "SELECT * FROM vw_qualidade_entre_bancos ORDER BY verificacao"
        ).fetchall()
    return render_template(
        "homologacao.html",
        contagens=contagens,
        ultima=ultima,
        qualidade=qualidade,
    )


@app.post("/homologacao/carregar")
def homologacao_carregar():
    try:
        carregar_homologacao()
        flash("Homologação carregada a partir das views de produção.", "ok")
    except Exception as erro:
        flash(traduzir_erro(erro), "erro")
    destinos = {"homologacao": "homologacao", "dados": "dados", "inicio": "inicio"}
    return redirect(url_for(destinos.get(request.form.get("voltar"), "homologacao")))


@app.get("/crud")
def crud():
    return render_template("crud_indice.html", tabelas=TABELAS)


@app.get("/crud/<tabela>")
def crud_lista(tabela):
    meta = _meta(tabela)
    with bd() as conn:
        _checar_ordem(meta["ordem"])
        linhas = conn.execute(
            f"SELECT * FROM {tabela} ORDER BY {meta['ordem']}"
        ).fetchall()
        mapas = _mapas(conn, meta, linhas)
    tipos = {campo["nome"]: campo["tipo"] for campo in meta["campos"]}
    rotulos = {campo["nome"]: campo["rotulo"] for campo in meta["campos"]}
    return render_template(
        "crud_lista.html",
        tabela=tabela,
        meta=meta,
        linhas=linhas,
        mapas=mapas,
        tipos=tipos,
        rotulos=rotulos,
    )


@app.route("/crud/<tabela>/novo", methods=["GET", "POST"])
def crud_novo(tabela):
    return _formulario(tabela, None)


@app.route("/crud/<tabela>/<int:registro_id>", methods=["GET", "POST"])
def crud_editar(tabela, registro_id):
    return _formulario(tabela, registro_id)


@app.post("/crud/<tabela>/<int:registro_id>/excluir")
def crud_excluir(tabela, registro_id):
    _meta(tabela)
    with bd() as conn:
        if tabela == "pedido":
            _excluir_pedido(conn, registro_id)
        else:
            try:
                conn.execute(f"DELETE FROM {tabela} WHERE id = ?", (registro_id,))
                flash("Registro excluído.", "ok")
            except sqlite3.IntegrityError as erro:
                flash(traduzir_erro(erro), "erro")
    return redirect(url_for("crud_lista", tabela=tabela))


@app.get("/clientes/<int:registro_id>/versoes")
def versoes(registro_id):
    with bd() as conn:
        cliente = conn.execute(
            "SELECT * FROM cliente WHERE id = ?", (registro_id,)
        ).fetchone()
        if cliente is None:
            abort(404)
        linhas = conn.execute(
            """
            SELECT versao, nome, cidade, uf, valido_de, valido_ate, vigente
              FROM (
                SELECT versao, nome, cidade, uf, atualizado_em AS valido_de,
                       NULL AS valido_ate, 1 AS vigente
                  FROM cliente
                 WHERE id = ?
                UNION ALL
                SELECT versao, nome, cidade, uf, valido_de, valido_ate, 0
                  FROM cliente_versao
                 WHERE id_cliente = ?
              )
             ORDER BY versao
            """,
            (registro_id, registro_id),
        ).fetchall()
    return render_template("versoes.html", cliente=cliente, linhas=linhas)


@app.get("/auditoria")
def auditoria():
    filtro = request.args.get("tabela", "").strip()
    with bd() as conn:
        tabelas = [
            linha[0]
            for linha in conn.execute(
                "SELECT DISTINCT tabela FROM auditoria ORDER BY tabela"
            )
        ]
        if filtro and filtro not in tabelas:
            filtro = ""
        if filtro:
            linhas = conn.execute(
                """
                SELECT * FROM auditoria
                 WHERE tabela = ?
                 ORDER BY id DESC
                 LIMIT 300
                """,
                (filtro,),
            ).fetchall()
            total = conn.execute(
                "SELECT COUNT(*) AS n FROM auditoria WHERE tabela = ?", (filtro,)
            ).fetchone()["n"]
        else:
            linhas = conn.execute(
                "SELECT * FROM auditoria ORDER BY id DESC LIMIT 300"
            ).fetchall()
            total = contar(conn, "auditoria")
    return render_template(
        "auditoria.html", linhas=linhas, tabelas=tabelas, filtro=filtro, total=total
    )


@app.route("/pesquisa", methods=["GET", "POST"])
def pesquisa():
    fonte_id = request.values.get("fonte") or "vw_pedidos_detalhados"
    if fonte_id not in FONTES:
        fonte_id = "vw_pedidos_detalhados"
    fonte = FONTES[fonte_id]
    marcar_todos = request.method == "GET"
    selecionados = request.form.getlist("campos")
    filtros = []
    for indice in range(3):
        filtros.append(
            (
                request.form.get(f"f_col_{indice}", ""),
                request.form.get(f"f_op_{indice}", ""),
                request.form.get(f"f_val_{indice}", ""),
            )
        )
    acao = request.form.get("acao", "")
    colunas = []
    linhas = []
    erro = None
    if request.method == "POST":
        try:
            limite = LIMITE_ARQUIVO if acao in {"csv", "xlsx"} else LIMITE_TELA
            sql, params, nomes = montar(fonte_id, selecionados, filtros, limite)
            with bd() as conn:
                registros = conn.execute(sql, params).fetchall()
            linhas = [tuple(row[nome] for nome in nomes) for row in registros]
            colunas = nomes
            if acao in {"csv", "xlsx"}:
                return _exportar(fonte, fonte_id, nomes, linhas, acao)
        except FonteInvalida:
            erro = "Fonte de dados desconhecida."
        except sqlite3.Error as falha:
            erro = traduzir_erro(falha)
    return render_template(
        "pesquisa.html",
        fontes=FONTES,
        grupos=grupos_fontes(),
        fonte=fonte,
        fonte_id=fonte_id,
        selecionados=selecionados,
        marcar_todos=marcar_todos,
        filtros=filtros,
        colunas=colunas,
        linhas=linhas,
        erro=erro,
        operadores=[
            ("igual", "Igual a"),
            ("contem", "Contém"),
            ("maior_igual", "Maior ou igual"),
            ("menor_igual", "Menor ou igual"),
            ("vazio", "Está vazio"),
        ],
    )


@app.get("/dados")
def dados():
    with bd() as conn:
        resumo = conn.execute("SELECT * FROM homologacao.vw_resumo_vendas").fetchone()
        vendas = conn.execute("SELECT * FROM homologacao.vw_vendas_mensais").fetchall()
        lojas = conn.execute("SELECT * FROM homologacao.vw_vendas_por_loja").fetchall()
        categorias = conn.execute(
            "SELECT * FROM homologacao.vw_margem_por_categoria"
        ).fetchall()
        livros = conn.execute(
            "SELECT * FROM homologacao.vw_margem_por_livro LIMIT 8"
        ).fetchall()
        pareto = conn.execute("SELECT * FROM homologacao.vw_pareto_livros").fetchall()
        operacional = conn.execute(
            "SELECT * FROM vw_qualidade_operacional"
        ).fetchall()
        modelo = conn.execute(
            "SELECT * FROM homologacao.vw_qualidade_modelo"
        ).fetchall()
        entre = conn.execute(
            "SELECT * FROM vw_qualidade_entre_bancos"
        ).fetchall()
        ultima = conn.execute("SELECT * FROM vw_ultima_carga").fetchone()
    return render_template(
        "dados.html",
        resumo=resumo,
        vendas=vendas,
        lojas=lojas,
        categorias=categorias,
        livros=livros,
        pareto=pareto,
        classes=Counter(linha["classe_abc"] for linha in pareto),
        operacional=operacional,
        modelo=modelo,
        entre=entre,
        ultima=ultima,
        carga_ok=all(linha["situacao"] == "ok" for linha in entre),
    )


@app.post("/restaurar")
def restaurar():
    inicializar()
    flash("Demonstração restaurada. As alterações feitas na interface foram apagadas.", "ok")
    return redirect(url_for("inicio"))


@app.post("/operador")
def operador():
    nome = (request.form.get("operador") or "").strip() or "operador"
    session["operador"] = nome[:40]
    voltar = request.form.get("voltar") or "/"
    if not voltar.startswith("/") or voltar.startswith("//"):
        voltar = "/"
    return redirect(voltar)


@app.errorhandler(404)
def nao_encontrado(_erro):
    return render_template("404.html"), 404


def _formulario(tabela, registro_id):
    meta = _meta(tabela)
    with bd() as conn:
        registro = None
        if registro_id is not None:
            registro = conn.execute(
                f"SELECT * FROM {tabela} WHERE id = ?", (registro_id,)
            ).fetchone()
            if registro is None:
                abort(404)
        if request.method == "POST":
            dados, erros = _interpretar(meta, request.form)
            _completar_preco(conn, tabela, dados, erros)
            if not erros:
                cidade_antes = None
                if tabela == "cliente" and registro is not None:
                    cidade_antes = registro["cidade"]
                try:
                    _gravar(conn, tabela, registro_id, dados)
                except sqlite3.IntegrityError as erro:
                    erros = [traduzir_erro(erro)]
                else:
                    return _depois_de_salvar(tabela, registro_id, dados, cidade_antes)
            valores = _valores_exibicao(meta, registro, request.form)
        else:
            erros = []
            valores = _valores_exibicao(meta, registro, None)
            if (
                tabela == "item_pedido"
                and registro_id is None
                and request.args.get("id_pedido")
            ):
                valores["id_pedido"] = request.args.get("id_pedido")
        opcoes = _opcoes(conn, meta)
        itens = []
        if tabela == "pedido" and registro is not None:
            itens = conn.execute(
                """
                SELECT i.id, l.titulo, i.quantidade, i.preco_unitario, i.desconto
                  FROM item_pedido i
                  JOIN livro l ON l.id = i.id_livro
                 WHERE i.id_pedido = ?
                 ORDER BY i.id
                """,
                (registro_id,),
            ).fetchall()
    return render_template(
        "crud_form.html",
        tabela=tabela,
        meta=meta,
        registro=registro,
        registro_id=registro_id,
        valores=valores,
        opcoes=opcoes,
        erros=erros,
        itens=itens,
    )


def _depois_de_salvar(tabela, registro_id, dados, cidade_antes):
    if tabela == "cliente" and cidade_antes and cidade_antes != dados.get("cidade"):
        flash(
            "Cidade alterada. O trigger gravou a versão anterior do cliente.",
            "ok",
        )
        return redirect(url_for("versoes", registro_id=registro_id))
    if tabela == "item_pedido":
        flash(
            "Item salvo. O trigger recalculou o total do pedido. "
            "A homologação só recebe a venda numa nova carga.",
            "ok",
        )
        return redirect(url_for("crud_editar", tabela="pedido", registro_id=dados["id_pedido"]))
    flash("Registro salvo.", "ok")
    return redirect(url_for("crud_lista", tabela=tabela))


def _interpretar(meta, form):
    dados = {}
    erros = []
    for campo in meta["campos"]:
        if campo.get("somente_leitura"):
            continue
        bruto = (form.get(campo["nome"]) or "").strip()
        if campo["tipo"] == "uf":
            bruto = bruto.upper()
        if bruto == "":
            if campo["tipo"] == "desconto":
                dados[campo["nome"]] = 0.0
            elif campo.get("obrigatorio"):
                erros.append(f"{campo['rotulo']} é obrigatório.")
                dados[campo["nome"]] = None
            else:
                dados[campo["nome"]] = None
            continue
        try:
            dados[campo["nome"]] = _converter(campo, bruto)
        except ValueError as erro:
            erros.append(str(erro))
            dados[campo["nome"]] = None
    return dados, erros


def _converter(campo, bruto):
    tipo = campo["tipo"]
    rotulo = campo["rotulo"]
    if tipo == "uf":
        if len(bruto) != 2 or not bruto.isalpha():
            raise ValueError("UF deve ter duas letras.")
        return bruto
    if tipo in {"fk", "numero"}:
        try:
            return int(bruto)
        except ValueError as erro:
            raise ValueError(f"{rotulo} precisa ser um número inteiro.") from erro
    if tipo == "moeda":
        valor = _para_float(bruto, rotulo)
        if valor < 0:
            raise ValueError(f"{rotulo} não pode ser negativo.")
        return round(valor, 2)
    if tipo == "desconto":
        percentual = _para_float(bruto, "Desconto")
        if percentual < 0 or percentual >= 100:
            raise ValueError("Desconto precisa ficar entre 0 e 99,99%.")
        return round(percentual / 100.0, 4)
    if tipo == "opcoes" and bruto not in campo["opcoes"]:
        raise ValueError(f"{rotulo} inválido.")
    if tipo == "data":
        if len(bruto) != 10 or bruto[4] != "-" or bruto[7] != "-":
            raise ValueError(f"{rotulo} precisa ser uma data.")
        return bruto
    return bruto


def _para_float(bruto, rotulo):
    texto = bruto.strip()
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    else:
        texto = texto.replace(",", ".")
    try:
        return float(texto)
    except ValueError as erro:
        raise ValueError(f"{rotulo} precisa ser um número.") from erro


def _completar_preco(conn, tabela, dados, erros):
    if tabela != "item_pedido" or dados.get("preco_unitario") is not None:
        return
    if any("Preço" in erro for erro in erros):
        return
    livro = None
    if dados.get("id_livro"):
        livro = conn.execute(
            "SELECT preco_tabela FROM livro WHERE id = ?", (dados["id_livro"],)
        ).fetchone()
    if livro:
        dados["preco_unitario"] = livro["preco_tabela"]
    else:
        erros.append("Informe o preço unitário ou escolha um livro.")


def _gravar(conn, tabela, registro_id, dados):
    meta = TABELAS[tabela]
    colunas = []
    for campo in meta["campos"]:
        if campo.get("somente_leitura"):
            continue
        if not _IDENT.fullmatch(campo["nome"]):
            raise ValueError(campo["nome"])
        colunas.append(campo["nome"])
    valores = [dados[nome] for nome in colunas]
    if registro_id is None:
        marcas = ", ".join("?" for _ in colunas)
        conn.execute(
            f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES ({marcas})",
            valores,
        )
    else:
        atribuicoes = ", ".join(f"{nome} = ?" for nome in colunas)
        conn.execute(
            f"UPDATE {tabela} SET {atribuicoes} WHERE id = ?",
            [*valores, registro_id],
        )


def _valores_exibicao(meta, registro, form):
    valores = {}
    for campo in meta["campos"]:
        nome = campo["nome"]
        if form is not None and not campo.get("somente_leitura"):
            valores[nome] = form.get(nome, "")
            continue
        if registro is None or registro[nome] is None:
            if nome == "status" and registro is None and form is None:
                valores[nome] = "ABERTO"
            elif campo["tipo"] == "data" and registro is None and form is None:
                valores[nome] = date.today().isoformat()
            else:
                valores[nome] = ""
            continue
        if campo["tipo"] == "desconto":
            valores[nome] = f"{float(registro[nome]) * 100:g}"
        else:
            valores[nome] = registro[nome]
    return valores


def _opcoes(conn, meta):
    opcoes = {}
    for campo in meta["campos"]:
        if campo["tipo"] != "fk":
            continue
        referencia = campo["referencia"]
        mostra = campo["mostra"]
        if not _IDENT.fullmatch(referencia) or not _IDENT.fullmatch(mostra):
            continue
        opcoes[campo["nome"]] = conn.execute(
            f"SELECT id, {mostra} AS rotulo FROM {referencia} ORDER BY {mostra}"
        ).fetchall()
    return opcoes


def _mapas(conn, meta, linhas):
    mapas = {}
    for campo in meta["campos"]:
        if campo["tipo"] != "fk":
            continue
        ids = sorted({linha[campo["nome"]] for linha in linhas if linha[campo["nome"]] is not None})
        if not ids:
            mapas[campo["nome"]] = {}
            continue
        referencia = campo["referencia"]
        mostra = campo["mostra"]
        marcas = ", ".join("?" for _ in ids)
        achados = conn.execute(
            f"SELECT id, {mostra} AS rotulo FROM {referencia} WHERE id IN ({marcas})",
            ids,
        ).fetchall()
        mapas[campo["nome"]] = {linha["id"]: linha["rotulo"] for linha in achados}
    return mapas


def _excluir_pedido(conn, registro_id):
    conn.execute("SAVEPOINT excluir_pedido")
    try:
        conn.execute("DELETE FROM pedido WHERE id = ?", (registro_id,))
    except sqlite3.IntegrityError as erro:
        conn.execute("ROLLBACK TO SAVEPOINT excluir_pedido")
        texto = str(erro)
        if "Não é permitido" in texto:
            flash(texto, "erro")
            return
        if "FOREIGN KEY" in texto:
            conn.execute(
                "DELETE FROM pagamento WHERE id_pedido = ?", (registro_id,)
            )
            conn.execute(
                "DELETE FROM item_pedido WHERE id_pedido = ?", (registro_id,)
            )
            conn.execute("DELETE FROM pedido WHERE id = ?", (registro_id,))
            flash("Pedido excluído.", "ok")
            return
        flash(traduzir_erro(erro), "erro")
        return
    conn.execute("RELEASE SAVEPOINT excluir_pedido")
    flash("Pedido excluído.", "ok")


def _exportar(fonte, fonte_id, nomes, linhas, acao):
    rotulos = [fonte["colunas"][nome]["rotulo"] for nome in nomes]
    tipos = [fonte["colunas"][nome]["tipo"] for nome in nomes]
    if acao == "csv":
        conteudo = gerar_csv(rotulos, linhas)
        mime = "text/csv; charset=utf-8"
        extensao = "csv"
    else:
        conteudo = gerar_excel(rotulos, linhas, tipos)
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        extensao = "xlsx"
    return Response(
        conteudo,
        mimetype=mime,
        headers={
            "Content-Disposition": f"attachment; filename=relatorio-{fonte_id}.{extensao}"
        },
    )


def _meta(tabela):
    if tabela not in TABELAS or not _IDENT.fullmatch(tabela):
        abort(404)
    return TABELAS[tabela]


def _checar_ordem(ordem):
    if not re.fullmatch(r"[a-z_]+( DESC| ASC)?", ordem):
        abort(404)


def _contar_objetos(conn, origem, tipo):
    catalogo = "sqlite_master" if origem == "producao" else "homologacao.sqlite_master"
    return conn.execute(
        f"""
        SELECT COUNT(*) AS n
          FROM {catalogo}
         WHERE type = ? AND name NOT LIKE 'sqlite_%'
        """,
        (tipo,),
    ).fetchone()["n"]


def _agrupar(linhas):
    grupos = {"table": [], "view": [], "trigger": []}
    for linha in linhas:
        grupos[linha["tipo"]].append(linha)
    return grupos


if __name__ == "__main__":
    garantir_bancos()
    porta = int(os.environ.get("PORT", "5050"))
    app.run(host="127.0.0.1", port=porta, debug=False)
