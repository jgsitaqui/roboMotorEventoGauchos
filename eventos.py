"""Programa simples para cadastrar e consultar eventos tradicionalistas gaúchos.

Como iniciar: python eventos.py
Os eventos ficam guardados no arquivo eventos.json, nesta mesma pasta.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path


ARQUIVO_DADOS = Path(__file__).with_name("eventos.json")
NAO_LOCALIZADO = "NÃO LOCALIZADO"
SITUACOES_VALIDAS = (
    "CONFIRMAÇÃO OFICIAL",
    "FONTE SECUNDÁRIA",
    "PENDENTE DE VERIFICAÇÃO",
)


# @dataclass cria automaticamente funções úteis para guardar os dados do evento.
@dataclass
class Evento:
    nome: str
    categoria: str
    data: str
    horario: str = NAO_LOCALIZADO
    cidade: str = NAO_LOCALIZADO
    local: str = NAO_LOCALIZADO
    endereco: str = NAO_LOCALIZADO
    atracoes: str = NAO_LOCALIZADO
    valor: str = NAO_LOCALIZADO
    organizador: str = NAO_LOCALIZADO
    contato: str = NAO_LOCALIZADO
    fonte_original: str = NAO_LOCALIZADO
    link: str = NAO_LOCALIZADO
    situacao: str = "PENDENTE DE VERIFICAÇÃO"
    observacoes: str = ""
    encontrado_em: str = date.today().isoformat()


def carregar_eventos() -> list[Evento]:
    """Lê os eventos salvos. Se o arquivo ainda não existe, começa sem eventos."""
    if not ARQUIVO_DADOS.exists():
        return []
    try:
        lista_de_dados = json.loads(ARQUIVO_DADOS.read_text(encoding="utf-8"))
        eventos = []
        for dados_do_evento in lista_de_dados:
            # Compatibilidade com registros salvos antes de "status" virar "situacao".
            if "status" in dados_do_evento and "situacao" not in dados_do_evento:
                dados_do_evento["situacao"] = dados_do_evento.pop("status")
            eventos.append(Evento(**dados_do_evento))
        return eventos
    except (json.JSONDecodeError, TypeError, KeyError) as erro:
        raise RuntimeError(f"Não consegui ler {ARQUIVO_DADOS.name}: {erro}") from erro


def salvar_eventos(eventos: list[Evento]) -> None:
    """Transforma os eventos em texto JSON e grava no arquivo."""
    ARQUIVO_DADOS.write_text(
        json.dumps(
            [asdict(evento) for evento in eventos],
            ensure_ascii=False,  # Mantém acentos, como em "Gaúcho".
            indent=2,  # Organiza o arquivo para ficar fácil de ler.
        ),
        encoding="utf-8",
    )


def pedir(texto: str, padrao: str = NAO_LOCALIZADO) -> str:
    """Pergunta um dado. Se a pessoa só apertar Enter, usa o valor padrão."""
    resposta = input(f"{texto} [{padrao}]: ").strip()
    return resposta or padrao


def cadastrar(eventos: list[Evento]) -> None:
    """Pede os dados de um evento e adiciona o evento à lista."""
    print("\nCadastro de evento (campos sem informação podem ficar como NÃO LOCALIZADO).")
    nome = pedir("Nome do evento", "")
    if not nome:
        print("Cadastro cancelado: o nome é obrigatório.")
        return

    data_evento = pedir("Data (AAAA-MM-DD)", "")
    try:
        date.fromisoformat(data_evento)
    except ValueError:
        print("Data inválida. Use o formato AAAA-MM-DD. Cadastro cancelado.")
        return

    # A comparação avisa se já existe um evento com o mesmo nome e a mesma data.
    for numero_evento, evento_existente in enumerate(eventos, start=1):
        if evento_existente.nome.casefold() == nome.casefold() and evento_existente.data == data_evento:
            print(f"Possível duplicidade: o evento {numero_evento} tem o mesmo nome e data.")

    print("Situação: 1) Confirmação oficial  2) Fonte secundária  3) Pendente")
    opcao_situacao = pedir("Escolha", "3")
    situacao = {
        "1": SITUACOES_VALIDAS[0],
        "2": SITUACOES_VALIDAS[1],
        "3": SITUACOES_VALIDAS[2],
    }.get(opcao_situacao)
    if situacao is None:
        print("Opção inválida. Cadastro cancelado.")
        return

    eventos.append(
        Evento(
            nome=nome,
            data=data_evento,
            categoria=pedir("Categoria"),
            horario=pedir("Horário"),
            cidade=pedir("Cidade"),
            local=pedir("Local ou entidade"),
            endereco=pedir("Endereço"),
            atracoes=pedir("Atrações"),
            valor=pedir("Valor"),
            organizador=pedir("Organizador"),
            contato=pedir("Contato público"),
            fonte_original=pedir("Nome da fonte"),
            link=pedir("Link da publicação"),
            situacao=situacao,
            observacoes=pedir("Observações", ""),
        )
    )
    salvar_eventos(eventos)
    print("Evento salvo em eventos.json. A divulgação ainda depende de aprovação humana.")


def listar(eventos: list[Evento]) -> None:
    """Mostra os eventos cadastrados, organizados por cidade e data."""
    if not eventos:
        print("\nNenhum evento cadastrado.")
        return
    print(f"\nEventos cadastrados: {len(eventos)}")
    eventos_ordenados = sorted(eventos, key=lambda evento: (evento.cidade, evento.data))
    for numero_evento, evento in enumerate(eventos_ordenados, start=1):
        print(f"\n{numero_evento}. {evento.nome} — {evento.cidade} — {evento.data}")
        print(f"   Categoria: {evento.categoria} | Situação: {evento.situacao}")
        print(f"   Local: {evento.local} | Horário: {evento.horario}")
        print(f"   Fonte: {evento.fonte_original} | Link: {evento.link}")


def relatorio(eventos: list[Evento]) -> None:
    """Conta quantos eventos há por categoria, cidade e situação."""
    print(f"\nTotal de eventos: {len(eventos)}")
    grupos_de_dados = (
        ("Categorias", [evento.categoria for evento in eventos]),
        ("Municípios", [evento.cidade for evento in eventos]),
        ("Situações", [evento.situacao for evento in eventos]),
    )
    for nome_do_grupo, lista_de_nomes in grupos_de_dados:
        print(f"\n{nome_do_grupo}:")
        if not lista_de_nomes:
            print("  Nenhum dado")
        for nome, quantidade in Counter(lista_de_nomes).most_common():
            print(f"  {nome}: {quantidade}")


def iniciar_programa() -> None:
    """Mostra o menu e chama a função escolhida pela pessoa."""
    try:
        eventos = carregar_eventos()
    except RuntimeError as erro:
        print(erro)
        return

    while True:
        print("\n=== Pesquisador de Eventos Gaúchos ===")
        print("1. Cadastrar evento")
        print("2. Listar eventos")
        print("3. Ver resumo")
        print("0. Sair")
        opcao_escolhida = input("Opção: ").strip()
        if opcao_escolhida == "1":
            cadastrar(eventos)
        elif opcao_escolhida == "2":
            listar(eventos)
        elif opcao_escolhida == "3":
            relatorio(eventos)
        elif opcao_escolhida == "0":
            print("Até mais!")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    iniciar_programa()
