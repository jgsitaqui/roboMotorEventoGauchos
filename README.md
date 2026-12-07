# Robô Pesquisador de Eventos Gaúchos

Programa de teste em Python para pesquisar páginas relacionadas a eventos gaúchos e guardar links para revisão humana.

## O que o programa faz

- Pesquisa por município e categoria.
- Permite escolher entre web geral, Facebook, Instagram, TikTok, site do MTG/RS e páginas sobre CTGs e piquetes.
- Guarda título, resumo, link, categoria, município e data da pesquisa em `resultados_pesquisa.json`.
- Marca os resultados como pendentes de verificação. O programa não confirma nem publica eventos automaticamente.
- O arquivo `eventos.py` permite cadastrar eventos manualmente e gerar um resumo.

## O que é necessário

- Python 3.10 ou mais recente.
- Acesso à internet para fazer buscas.

## Preparar no Windows PowerShell

Abra o PowerShell nesta pasta e crie o ambiente virtual:

```powershell
py -3 -m venv .venv
```

Ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação, permita scripts apenas nesta janela:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
```

Ative o ambiente novamente e instale a dependência:

```powershell
python -m pip install -r requirements.txt
```

## Iniciar a pesquisa

Com o ambiente virtual ativo:

```powershell
python robo_pesquisador.py
```

O robô perguntará o município, a categoria e onde pesquisar. Os resultados ficam no arquivo local `resultados_pesquisa.json`.

## Cadastrar eventos manualmente

```powershell
python eventos.py
```

Os eventos cadastrados ficam no arquivo local `eventos.json`.

## Limitações da busca

O robô consulta DuckDuckGo, Brave e Yahoo por meio da biblioteca `ddgs`. Os filtros para redes sociais pedem links públicos que esses buscadores consigam encontrar; o programa não entra em contas nem acessa conteúdo privado. A busca direta no Google não está configurada. Verifique cada publicação e confirme as informações com a organização antes de divulgar um evento.
