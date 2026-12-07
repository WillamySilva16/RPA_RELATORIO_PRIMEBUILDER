"""
Compara as colunas do último relatório baixado com o cabeçalho da aba.
SÓ LÊ — não altera a planilha.

Uso (dentro da pasta do robô):
    python comparar_colunas.py
"""

import pandas as pd

import main as robo


def ler_cabecalho(arquivo):
    resultado = {}
    for enc in ("utf-8-sig", "cp1252"):
        try:
            df = pd.read_csv(arquivo, sep=";", encoding=enc, dtype=str, nrows=5)
            resultado[enc] = [str(c).strip() for c in df.columns]
        except Exception as exc:
            resultado[enc] = f"ERRO: {exc}"
    return resultado


def main():
    arquivos = sorted(
        [p for p in robo.DOWNLOAD_DIR.glob("*") if p.suffix.lower() in (".zip", ".csv")],
        key=lambda p: p.stat().st_mtime,
    )
    if not arquivos:
        print("Nenhum relatório na pasta downloads. Rode o robô uma vez antes.")
        return
    arquivo = arquivos[-1]
    print(f"Arquivo: {arquivo.name}\n")

    cabecalhos = ler_cabecalho(arquivo)
    utf8 = cabecalhos["utf-8-sig"]
    cp = cabecalhos["cp1252"]
    if isinstance(utf8, list):
        print("Arquivo está em UTF-8 (lido sem erro como UTF-8).")
        csv_cols = utf8
    else:
        print(f"Arquivo NÃO é UTF-8 ({utf8}). Usando cp1252.")
        csv_cols = cp
    if isinstance(utf8, list) and isinstance(cp, list) and utf8 != cp:
        print(">>> ATENÇÃO: lendo como cp1252 (como o robô faz hoje) os nomes saem diferentes:")
        for a, b in zip(utf8, cp):
            if a != b:
                print(f"      '{a}'  vira  '{b}'")
    print()

    ws = robo.get_worksheet()
    sheet_cols = [str(c).strip() for c in ws.row_values(1)]

    print(f"Colunas no relatório: {len(csv_cols)}")
    print(f"Colunas na aba '{ws.title}': {len(sheet_cols)}\n")

    from gspread.utils import rowcol_to_a1

    print("=== Na ABA, mas NÃO vêm mais no relatório (ficam vazias nas linhas novas):")
    for i, c in enumerate(sheet_cols, start=1):
        if c not in csv_cols:
            print(f"   {rowcol_to_a1(1, i)[:-1]:>3}  '{c}'")

    print("\n=== No RELATÓRIO, mas ainda NÃO existem na aba (o robô vai criar no final):")
    for c in csv_cols:
        if c not in sheet_cols:
            print(f"   (nova) '{c}'")

    print("\n=== Todas as colunas da ABA (letra, nome, se vem no relatório):")
    for i, c in enumerate(sheet_cols, start=1):
        marca = "ok" if c in csv_cols else "NÃO VEM"
        print(f"   {rowcol_to_a1(1, i)[:-1]:>3}  {marca:<8} '{c}'")

    print("\n=== Ordem completa do relatório:")
    for i, c in enumerate(csv_cols, start=1):
        print(f"   {i:>2}. {c}")


if __name__ == "__main__":
    main()
