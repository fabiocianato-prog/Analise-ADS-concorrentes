"""
Coleta anúncios ativos dos concorrentes via Meta Ads Library API
e gera relatório semanal em português.
"""

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN", "")
AD_REACHED_COUNTRIES = ["BR"]

CONCORRENTES = [
    "799335903256792",
    "397960920064105",
    "100069231527179",
    "61585838494527",
    "204956190126815",
    "100083641268889",
    "279526965441489",
    "106606495794600",
    "194658554755609",
    "61566534453653",
    "100093574322734",
]

FIELDS = ",".join([
    "id",
    "page_id",
    "page_name",
    "ad_creation_time",
    "ad_delivery_start_time",
    "ad_delivery_stop_time",
    "ad_creative_bodies",
    "ad_creative_link_captions",
    "ad_creative_link_descriptions",
    "ad_creative_link_titles",
    "publisher_platforms",
    "estimated_audience_size",
    "impressions",
    "spend",
    "ad_snapshot_url",
    "languages",
    "currency",
])

BASE_URL = "https://graph.facebook.com/v19.0/ads_archive"
LIMITE_POR_PAGINA = 25


def buscar_anuncios_concorrente(page_id: str) -> list[dict]:
    sete_dias_atras = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

    params = {
        "search_terms": "",
        "ad_reached_countries": '["BR"]',
        "search_page_ids": page_id,
        "ad_active_status": "ACTIVE",
        "ad_delivery_date_min": sete_dias_atras,
        "fields": FIELDS,
        "limit": LIMITE_POR_PAGINA,
        "access_token": META_ACCESS_TOKEN,
    }

    todos_anuncios = []

    try:
        while True:
            resposta = requests.get(BASE_URL, params=params, timeout=30)
            resposta.raise_for_status()
            dados = resposta.json()

            if "error" in dados:
                print(f"  Erro API para página {page_id}: {dados['error'].get('message', '')}")
                break

            anuncios = dados.get("data", [])
            todos_anuncios.extend(anuncios)

            # Paginação
            proximo = dados.get("paging", {}).get("next")
            if not proximo or len(todos_anuncios) >= 100:
                break

            # Usa o cursor de paginação para a próxima requisição
            params = {"access_token": META_ACCESS_TOKEN}
            BASE_URL_next = proximo
            resposta = requests.get(BASE_URL_next, timeout=30)
            resposta.raise_for_status()
            dados = resposta.json()
            anuncios = dados.get("data", [])
            todos_anuncios.extend(anuncios)
            if not dados.get("paging", {}).get("next"):
                break
            break  # Limita a 2 páginas por concorrente para não demorar demais

    except requests.exceptions.HTTPError as e:
        print(f"  HTTP {e.response.status_code} para página {page_id}: {e}")
    except requests.exceptions.RequestException as e:
        print(f"  Erro de conexão para página {page_id}: {e}")

    return todos_anuncios


def formatar_plataformas(plataformas: list) -> str:
    mapa = {
        "facebook": "Facebook",
        "instagram": "Instagram",
        "audience_network": "Audience Network",
        "messenger": "Messenger",
    }
    if not plataformas:
        return "Não informado"
    return ", ".join(mapa.get(p.lower(), p.capitalize()) for p in plataformas)


def formatar_alcance(estimativa: dict | None) -> str:
    if not estimativa:
        return "Não disponível"
    lower = estimativa.get("lower_bound", "")
    upper = estimativa.get("upper_bound", "")
    try:
        lower_fmt = f"{int(lower):,}".replace(",", ".")
        upper_fmt = f"{int(upper):,}".replace(",", ".")
        return f"{lower_fmt} – {upper_fmt}"
    except (ValueError, TypeError):
        return f"{lower} – {upper}"


def formatar_data(data_str: str | None) -> str:
    if not data_str:
        return "Não informada"
    try:
        dt = datetime.fromisoformat(data_str.replace("Z", "+00:00"))
        return dt.strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return data_str


def _primeiros_chars(lista: list, n: int = 400) -> str:
    if not lista:
        return ""
    texto = lista[0]
    if len(texto) > n:
        return texto[:n] + "..."
    return texto


def gerar_relatorio() -> tuple[str, str]:
    """
    Retorna (relatorio_completo, resumo_whatsapp).
    O relatório completo vai para relatorio.txt.
    O resumo compacto é enviado pelo WhatsApp.
    """
    if not META_ACCESS_TOKEN:
        raise ValueError("META_ACCESS_TOKEN não configurado no arquivo .env")

    agora = datetime.now()
    cabecalho = [
        "=" * 60,
        "RELATÓRIO DE ANÚNCIOS - META ADS LIBRARY",
        f"Gerado em: {agora.strftime('%d/%m/%Y %H:%M')}",
        "Período: últimos 7 dias  |  Status: ATIVOS",
        "=" * 60,
        "",
    ]

    corpo = []
    resumo_linhas = [
        f"📊 *Monitor de ADS Concorrentes*",
        f"Data: {agora.strftime('%d/%m/%Y')}",
        "",
    ]
    total_anuncios = 0

    for page_id in CONCORRENTES:
        print(f"Buscando anúncios: página {page_id}...")
        anuncios = buscar_anuncios_concorrente(page_id)

        # Mais recentes primeiro
        anuncios.sort(
            key=lambda x: x.get("ad_delivery_start_time") or x.get("ad_creation_time") or "",
            reverse=True,
        )

        nome_pagina = (
            anuncios[0].get("page_name", f"Página {page_id}") if anuncios else f"Página {page_id}"
        )
        qtd = len(anuncios)
        total_anuncios += qtd

        corpo.append("─" * 60)
        corpo.append(f"CONCORRENTE: {nome_pagina}")
        corpo.append(f"ID da página: {page_id}")
        corpo.append(f"Anúncios ativos (últimos 7 dias): {qtd}")
        corpo.append("")

        resumo_linhas.append(f"▸ *{nome_pagina}* — {qtd} anúncio(s) ativo(s)")

        if not anuncios:
            corpo.append("  Nenhum anúncio ativo encontrado.")
            corpo.append("")
            continue

        for i, ad in enumerate(anuncios, 1):
            data_inicio = formatar_data(
                ad.get("ad_delivery_start_time") or ad.get("ad_creation_time")
            )
            plataformas = formatar_plataformas(ad.get("publisher_platforms", []))
            alcance = formatar_alcance(ad.get("estimated_audience_size"))

            titulo = _primeiros_chars(ad.get("ad_creative_link_titles", []), 150)
            copy_texto = _primeiros_chars(ad.get("ad_creative_bodies", []), 500)
            descricao = _primeiros_chars(ad.get("ad_creative_link_descriptions", []), 200)
            snapshot = ad.get("ad_snapshot_url", "")

            corpo.append(f"  [{i}] ID do anúncio: {ad.get('id', 'N/A')}")
            corpo.append(f"      Data de início : {data_inicio}")
            corpo.append(f"      Plataformas    : {plataformas}")
            corpo.append(f"      Alcance est.   : {alcance}")

            if titulo:
                corpo.append(f"      Título         : {titulo}")
            if copy_texto:
                corpo.append(f"      Copy           : {copy_texto}")
            if descricao:
                corpo.append(f"      Descrição      : {descricao}")
            if snapshot:
                corpo.append(f"      Ver anúncio    : {snapshot}")

            corpo.append("")

            # No resumo do WhatsApp, mostra apenas o 1º anúncio de cada concorrente
            if i == 1:
                if titulo:
                    resumo_linhas.append(f"   Título: {titulo[:100]}")
                if copy_texto:
                    resumo_linhas.append(f"   Copy: {copy_texto[:120]}")
                resumo_linhas.append(f"   Início: {data_inicio} | {plataformas}")

        resumo_linhas.append("")

    rodape = [
        "=" * 60,
        f"TOTAL: {total_anuncios} anúncio(s) ativo(s) em {len(CONCORRENTES)} concorrentes",
        "=" * 60,
    ]

    relatorio_completo = "\n".join(cabecalho + corpo + rodape)

    resumo_linhas.append(f"Total: {total_anuncios} anúncios ativos")
    resumo_whatsapp = "\n".join(resumo_linhas)

    return relatorio_completo, resumo_whatsapp


def salvar_relatorio(conteudo: str, caminho: str = "relatorio.txt") -> None:
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"Relatório salvo em: {caminho}")


if __name__ == "__main__":
    relatorio, _ = gerar_relatorio()
    salvar_relatorio(relatorio)
    print(relatorio)
