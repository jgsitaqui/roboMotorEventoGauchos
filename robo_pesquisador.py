"""Robô simples para encontrar páginas sobre eventos tradicionalistas.

Inicie com: python robo_pesquisador.py
Os resultados vão para resultados_pesquisa.json como candidatos para revisão.
O robô não confirma eventos e não publica nada automaticamente.
"""

import json
from datetime import date
from pathlib import Path

try:
    from ddgs import DDGS
except ImportError:
    DDGS = None


# O arquivo será criado ao lado deste programa.
ARQUIVO_RESULTADOS = Path(__file__).with_name("resultados_pesquisa.json")

# Tentamos um buscador por vez. O modo automático pode desistir quando um deles
# demora, mesmo que outro mecanismo ainda pudesse responder.
MOTORES_DE_BUSCA = ("duckduckgo", "brave", "yahoo")

# Cada categoria tem palavras que ajudam a encontrar diferentes tipos de atividade.
CATEGORIAS_E_PALAVRAS = {
    "Música e entretenimento": ["baile gaúcho CTG", "fandango show gaúcho"],
    "Cultura e tradicionalismo": ["agenda CTG evento tradicionalista", "danças gaúchas encontro cultural"],
    "Esportes e competições": ["rodeio crioulo tiro de laço", "campeonato truco bocha CTG"],
    "Atividades campeiras": ["cavalgada festa campeira", "encontro de cavalarianos piquete"],
    "Eventos sociais e comunitários": ["CTG almoço jantar churrasco", "festa beneficente tradicionalista"],
    "Comércio e oportunidades": ["feira gaúcha artesanato pilchas", "selaria produtos campeiros feira rural"],
}

# Estes filtros pedem ao buscador páginas de uma rede ou entidade específica.
# Para CTGs, usamos palavras-chave porque não existe um único site para todos eles.
FONTES_PESQUISA = {
    "Web geral": "",
    "Facebook": "site:facebook.com",
    "Instagram": "site:instagram.com",
    "TikTok": "site:tiktok.com",
    "MTG do Rio Grande do Sul": "site:mtg.org.br",
    "CTGs e piquetes": "CTG piquete",
}


def carregar_resultados():
    """Abre os resultados anteriores para que novas buscas sejam acrescentadas."""
    if not ARQUIVO_RESULTADOS.exists():
        return []

    try:
        return json.loads(ARQUIVO_RESULTADOS.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print("Não consegui ler resultados_pesquisa.json: o arquivo parece estar danificado.")
        return []


def salvar_resultados(resultados):
    """Grava a lista completa de resultados num arquivo JSON legível."""
    ARQUIVO_RESULTADOS.write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def buscar_paginas(buscador, consulta):
    """Tenta buscadores individualmente e devolve o primeiro que responder."""
    erros_encontrados = []

    for motor in MOTORES_DE_BUSCA:
        try:
            paginas = buscador.text(
                consulta,
                region="br-pt",
                safesearch="moderate",
                max_results=5,
                backend=motor,
            )
            if paginas:
                return paginas, motor, erros_encontrados
        except Exception as erro:
            # Se um buscador falhar, tentamos o próximo da lista.
            if "no results found" not in str(erro).casefold():
                erros_encontrados.append(f"{motor}: {erro}")

    return [], "", erros_encontrados


def escolher_categoria():
    """Mostra as categorias e devolve a categoria escolhida."""
    lista_de_categorias = list(CATEGORIAS_E_PALAVRAS.keys())

    print("\nEscolha uma categoria:")
    for numero, categoria in enumerate(lista_de_categorias, start=1):
        print(f"{numero}. {categoria}")
    print("7. Todas as categorias")

    opcao = input("Número da categoria: ").strip()
    if opcao == "7":
        return lista_de_categorias

    if opcao.isdigit() and 1 <= int(opcao) <= len(lista_de_categorias):
        return [lista_de_categorias[int(opcao) - 1]]

    print("Opção inválida.")
    return []


def escolher_fontes():
    """Pergunta em quais tipos de site o robô deve procurar."""
    lista_de_fontes = list(FONTES_PESQUISA.keys())

    print("\nEscolha onde pesquisar:")
    for numero, fonte in enumerate(lista_de_fontes, start=1):
        print(f"{numero}. {fonte}")
    print("7. Todas as fontes")
    print("Observação: a busca direta no Google não está disponível nesta versão.")

    opcao = input("Número da fonte: ").strip()
    if opcao == "7":
        return lista_de_fontes

    if opcao.isdigit() and 1 <= int(opcao) <= len(lista_de_fontes):
        return [lista_de_fontes[int(opcao) - 1]]

    print("Opção inválida.")
    return []


def pesquisar(cidade, categorias, fontes):
    """Pesquisa na internet e guarda páginas encontradas como candidatas."""
    resultados_salvos = carregar_resultados()

    # Usamos o link como identificador para não guardar o mesmo resultado duas vezes.
    links_ja_salvos = {resultado.get("link") for resultado in resultados_salvos}
    novos_resultados = []
    buscas_sem_resultado = 0
    buscas_com_erro = 0

    try:
        # O tempo maior ajuda quando o buscador demora para responder.
        buscador = DDGS(timeout=12)

        for categoria in categorias:
            # Combinamos os termos da categoria para fazer uma busca por fonte.
            palavras_de_busca = " ".join(CATEGORIAS_E_PALAVRAS[categoria])

            for fonte in fontes:
                filtro_da_fonte = FONTES_PESQUISA[fonte]
                consulta = f"{filtro_da_fonte} {palavras_de_busca} {cidade} Rio Grande do Sul".strip()
                print(f"\nPesquisando em {fonte}: {consulta}")

                # Se um buscador falhar ou não achar links, tenta outro mecanismo.
                paginas_encontradas, motor_usado, erros_busca = buscar_paginas(
                    buscador,
                    consulta,
                )

                if not paginas_encontradas:
                    if erros_busca:
                        buscas_com_erro += 1
                        print("  Nenhum buscador respondeu com links.")
                        for erro_busca in erros_busca:
                            print(f"    {erro_busca}")
                    else:
                        buscas_sem_resultado += 1
                        print("  Os buscadores responderam, mas não encontraram links.")
                    continue

                print(f"  Resultados encontrados pelo buscador: {motor_usado}")

                for pagina in paginas_encontradas:
                    link = pagina.get("href", "")
                    if not link or link in links_ja_salvos:
                        continue

                    resultado = {
                        "titulo": pagina.get("title", "NÃO LOCALIZADO"),
                        "resumo": pagina.get("body", "NÃO LOCALIZADO"),
                        "link": link,
                        "municipio_pesquisado": cidade,
                        "categoria_pesquisada": categoria,
                        "fonte_pesquisada": fonte,
                        "consulta_feita": consulta,
                        "buscador": motor_usado,
                        "encontrado_em": date.today().isoformat(),
                        "situacao": "PENDENTE DE VERIFICAÇÃO",
                    }
                    novos_resultados.append(resultado)
                    links_ja_salvos.add(link)
                    print(f"  Encontrado: {resultado['titulo']}")

    except Exception as erro:
        print(f"Não foi possível iniciar o buscador: {erro}")

    resultados_salvos.extend(novos_resultados)
    salvar_resultados(resultados_salvos)
    print(f"\nNovos links encontrados: {len(novos_resultados)}")
    print(f"Total de links guardados: {len(resultados_salvos)}")
    print(f"Consultas sem resultados: {buscas_sem_resultado}")
    print(f"Consultas com erro: {buscas_com_erro}")
    if not novos_resultados:
        print("Nenhum link novo foi encontrado. Tente outra cidade ou pesquise novamente mais tarde.")
    print("Confira os links e confirme os dados antes de cadastrar um evento.")


def iniciar_robo():
    """Confere a dependência, pergunta o que pesquisar e inicia a busca."""
    if DDGS is None:
        print("Falta instalar a ferramenta de busca. Com o ambiente virtual ativo, rode:")
        print("python -m pip install -r requirements.txt")
        return

    cidade = input("Município para pesquisar [Porto Alegre]: ").strip()
    if not cidade:
        cidade = "Porto Alegre"

    categorias = escolher_categoria()
    if not categorias:
        return

    fontes = escolher_fontes()
    if fontes:
        pesquisar(cidade, categorias, fontes)


if __name__ == "__main__":
    iniciar_robo()
