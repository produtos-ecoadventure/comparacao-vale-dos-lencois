"""Gera o README.md a partir de dados/comparacao.csv. Uso: python3 scripts/gerar_readme.py"""
import csv
from itertools import groupby
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def reais(v):
    s = f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return s[:-3] if s.endswith(",00") else s


def pct(v):
    return f"{v * 100:+.1f}%".replace(".", ",") if abs(v) > 1e-9 else "0%"


linhas = list(csv.DictReader(open(RAIZ / "dados/comparacao.csv", encoding="utf-8")))
altas = [float(l["net_2027"]) / float(l["net_2026"]) - 1 for l in linhas if l["net_2026"]]
subiram, iguais, cairam = (sum(c) for c in zip(*[(a > 0, a == 0, a < 0) for a in altas]))

out = f"""# Comparação Vale dos Lençóis: 2026 x 2027

Tarifas NET do fornecedor, em reais. Página com busca e filtros: https://produtos-ecoadventure.github.io/comparacao-vale-dos-lencois/

- **Alta média:** {pct(sum(altas) / len(altas))} sobre o NET de 2026 (média simples dos serviços)
- **Valores comparados:** {len(altas)} ({subiram} subiram, {iguais} ficaram iguais, {cairam} caíram)
- **Validade:** junho a setembro de 2026 e junho a dezembro de 2027

"2026 +5%" é o valor anotado no PDF de 2026. Onde aparece "–", o PDF não traz esse valor.
"""
for cat, grupo in groupby(linhas, key=lambda l: l["categoria"]):
    out += f"\n## {cat}\n\n| Serviço | 2026 | 2026 +5% | 2027 | Dif. R$ | Sobre NET | Sobre +5% |\n|---|--:|--:|--:|--:|--:|--:|\n"
    for l in grupo:
        b = float(l["net_2027"])
        if not l["net_2026"]:
            out += f"| {l['servico']} | – | – | {reais(b)} | novo | – | – |\n"
            continue
        a = float(l["net_2026"])
        m = float(l["net_2026_mais_5"]) if l["net_2026_mais_5"] else None
        out += (f"| {l['servico']} | {reais(a)} | {reais(m) if m else '–'} | {reais(b)} | {reais(b - a)} "
                f"| {pct(b / a - 1)} | {pct(b / m - 1) if m else '–'} |\n")
out += """
## Mudanças nas regras em 2027

- **Guia sem Cadastur:** nos passeios do Parque Nacional, cobrança de 50% do valor NET.
- **Bagagem na lancha voadeira:** 1 mala de 15 kg e 1 mochila de 5 kg por cliente.
- **Travessia Caburé / Atins:** horário passou de 13h–14h para 12h30–14h.
- **Passeios com luau:** retorno passou das 21h para as 20h30.

## Arquivos

- `index.html`: a página, que lê os valores do CSV
- `dados/comparacao.csv`: os valores
- `tarifarios/`: os dois PDFs do fornecedor
- `scripts/gerar_readme.py`: refaz esta página a partir do CSV
"""
(RAIZ / "README.md").write_text(out, encoding="utf-8")
