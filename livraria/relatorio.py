"""Monta o relatório só com tabelas, campos e operadores conhecidos."""

import csv
import io
import re

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from livraria.catalogo import FONTES

class FonteInvalida(LookupError):
    pass


_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_RELACAO = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)?$")
_ORDEM = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(, [A-Za-z_][A-Za-z0-9_]*)*( DESC| ASC)?$")

OPERADORES = {
    "igual": "=",
    "contem": "LIKE",
    "maior_igual": ">=",
    "menor_igual": "<=",
    "vazio": "VAZIO",
}


def montar(fonte_id, campos, filtros, limite):
    fonte = FONTES.get(fonte_id)
    if fonte is None or not _RELACAO.fullmatch(fonte["relacao"]):
        raise FonteInvalida(str(fonte_id))
    permitidas = [nome for nome in fonte["colunas"] if _IDENT.fullmatch(nome)]
    pedidos = set(campos or [])
    escolhidos = [nome for nome in permitidas if nome in pedidos]
    if not escolhidos:
        escolhidos = permitidas
    clausulas = []
    params = []
    for coluna, operador, valor in filtros or []:
        if coluna not in fonte["colunas"] or operador not in OPERADORES:
            continue
        if operador == "vazio":
            clausulas.append(
                f"({coluna} IS NULL OR trim(CAST({coluna} AS TEXT)) = '')"
            )
            continue
        texto = "" if valor is None else str(valor).strip()
        if texto == "":
            continue
        if operador == "contem":
            escapado = (
                texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            )
            clausulas.append(f"CAST({coluna} AS TEXT) LIKE ? ESCAPE '\\'")
            params.append(f"%{escapado}%")
        else:
            clausulas.append(f"{coluna} {OPERADORES[operador]} ?")
            params.append(texto)
    sql = f"SELECT {', '.join(escolhidos)} FROM {fonte['relacao']}"
    if clausulas:
        sql += " WHERE " + " AND ".join(clausulas)
    ordem = fonte.get("ordem")
    if ordem and _ORDEM.fullmatch(ordem):
        sql += f" ORDER BY {ordem}"
    sql += " LIMIT ?"
    params.append(int(limite))
    return sql, params, escolhidos


def gerar_csv(rotulos, linhas):
    buffer = io.StringIO()
    buffer.write("\ufeff")
    escritor = csv.writer(buffer, delimiter=";", lineterminator="\n")
    escritor.writerow(rotulos)
    for linha in linhas:
        escritor.writerow([_csv(valor) for valor in linha])
    return buffer.getvalue().encode("utf-8")


def _csv(valor):
    if valor is None:
        return ""
    if isinstance(valor, float):
        return f"{valor:.2f}".replace(".", ",")
    return valor


def gerar_excel(rotulos, linhas, tipos):
    livro = Workbook()
    aba = livro.active
    aba.title = "Relatório"
    aba.append(rotulos)
    for celula in aba[1]:
        celula.font = Font(bold=True, color="FFFFFF", name="Calibri")
        celula.fill = PatternFill("solid", fgColor="1F4D3A")
    for linha in linhas:
        aba.append(list(linha))
    for indice, tipo in enumerate(tipos, start=1):
        formato = None
        if tipo == "moeda":
            formato = "#,##0.00"
        elif tipo in {"percentual", "desconto"}:
            formato = "0.00%"
        if not formato:
            continue
        for (celula,) in aba.iter_rows(min_row=2, min_col=indice, max_col=indice):
            if isinstance(celula.value, (int, float)):
                celula.number_format = formato
    aba.auto_filter.ref = aba.dimensions
    aba.freeze_panes = "A2"
    for coluna in aba.columns:
        largura = 12
        for celula in coluna:
            if celula.value is not None:
                largura = max(largura, min(len(str(celula.value)) + 2, 42))
        aba.column_dimensions[coluna[0].column_letter].width = largura
    buffer = io.BytesIO()
    livro.save(buffer)
    return buffer.getvalue()
