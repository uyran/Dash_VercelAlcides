"""Converte a planilha de votacao do Alcides Teixeira em src/data/votos.json.

Uso: python scripts/build_data.py
Requisitos: pip install openpyxl

Regras:
- Le a planilha "Votação por local.xlsx" desta pasta.
- Usa o mapa independente scripts/regioes_pe.json para atribuir a regiao de
  cada municipio.
- Ignora a linha final de total (sem municipio).
- Falha com erro se alguma cidade ficar sem regiao, se houver voto negativo
  ou se a planilha tiver outro candidato/cargo/ano.
"""

from __future__ import annotations

import json
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import openpyxl

BASE = Path(__file__).resolve().parent.parent
ORIGEM = BASE / "Votação por local.xlsx"
MAPA_REGIOES = BASE / "scripts" / "regioes_pe.json"
DESTINO = BASE / "src" / "data" / "votos.json"

COL_ANO, COL_CIDADE, COL_ZONA, COL_LOCAL, COL_ENDERECO = 0, 1, 2, 3, 4
COL_CARGO, COL_NUMERO, COL_NOME, COL_VOTOS = 5, 6, 7, 12

META = {
    "ano": 2026,
    "uf": "PE",
    "cargo": "Deputado Estadual",
    "numero": 70000,
    "nome": "ALCIDES TEIXEIRA NETO",
    "nomeCartao": "Alcides Teixeira Neto",
    "partido": "AVANTE/PE",
    "situacao": "Suplente",
}


def texto(v) -> str:
    return " ".join(str(v).split()).strip() if v is not None else ""


def normalizar(v) -> str:
    """Compara nomes sem diferenciar acentos, caixa ou espacos extras."""
    s = unicodedata.normalize("NFKD", texto(v))
    return "".join(c for c in s if not unicodedata.combining(c)).upper()


def principal() -> dict:
    if not ORIGEM.exists():
        sys.exit(f"Planilha nao encontrada: {ORIGEM}")
    if not MAPA_REGIOES.exists():
        sys.exit(f"Mapa de regioes nao encontrado: {MAPA_REGIOES}")

    mapa_bruto = json.loads(MAPA_REGIOES.read_text(encoding="utf-8"))
    mapa_regioes = {
        normalizar(cidade): regiao
        for cidade, regiao in mapa_bruto["cidades"].items()
    }

    wb = openpyxl.load_workbook(ORIGEM, data_only=True)
    ws = wb.active
    linhas = list(ws.iter_rows(min_row=2, values_only=True))

    brutas: list[tuple[str, str, int, str, str, int]] = []
    identificadores: set[tuple] = set()
    for row in linhas:
        if row[COL_CIDADE] is None:
            continue

        identificadores.add(
            (
                row[COL_ANO],
                row[COL_CARGO],
                row[COL_NUMERO],
                texto(row[COL_NOME]),
            )
        )

        cidade = texto(row[COL_CIDADE])
        zona = int(row[COL_ZONA])
        local = texto(row[COL_LOCAL])
        endereco = texto(row[COL_ENDERECO])
        votos = int(row[COL_VOTOS] or 0)
        if not cidade or not local:
            sys.exit(f"Linha invalida (cidade/local vazio): {row!r}")

        regiao = mapa_regioes.get(normalizar(cidade))
        if not regiao:
            sys.exit(f"Cidade sem regiao no mapa: {cidade}")

        brutas.append((regiao, cidade, zona, local, endereco, votos))

    esperado = (META["ano"], META["cargo"], META["numero"], META["nome"])
    if identificadores != {esperado}:
        sys.exit(f"Planilha com identificadores inesperados: {sorted(identificadores)}")

    if not brutas:
        sys.exit("A planilha nao tem linhas de votacao")

    if any(v < 0 for *_d, v in brutas):
        sys.exit("Existe voto negativo na planilha")

    regiao_da_cidade: dict[str, set[str]] = defaultdict(set)
    for regiao, cidade, *_resto in brutas:
        regiao_da_cidade[cidade].add(regiao)
    conflitos = {c: sorted(r) for c, r in regiao_da_cidade.items() if len(r) > 1}
    if conflitos:
        sys.exit(f"Cidades com mais de uma regiao: {conflitos}")

    regioes = sorted({c[0] for c in brutas})
    cidades = sorted({c[1] for c in brutas})
    locais = sorted({c[3] for c in brutas})
    enderecos = sorted({c[4] for c in brutas})

    idx_regiao = {v: i for i, v in enumerate(regioes)}
    idx_cidade = {v: i for i, v in enumerate(cidades)}
    idx_local = {v: i for i, v in enumerate(locais)}
    idx_endereco = {v: i for i, v in enumerate(enderecos)}

    linhas_out = [
        [
            idx_regiao[r],
            idx_cidade[c],
            z,
            idx_local[l],
            idx_endereco[e],
            v,
        ]
        for r, c, z, l, e, v in brutas
    ]

    arquivo = {
        "meta": META,
        "regioes": regioes,
        "cidades": cidades,
        "locais": locais,
        "enderecos": enderecos,
        "linhas": linhas_out,
    }

    total = sum(c[5] for c in brutas)
    print(f"linhas: {len(linhas_out)}")
    print(f"regioes: {len(regioes)} | cidades: {len(cidades)}")
    print(f"zonas: {len({c[2] for c in brutas})} | locais: {len(locais)}")
    print(f"votos totais: {total}")
    return arquivo


def main() -> None:
    arquivo = principal()
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(
        json.dumps(arquivo, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"gravado: {DESTINO} ({DESTINO.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
