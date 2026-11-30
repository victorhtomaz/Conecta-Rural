# Conecta Rural

Trabalho de Web Semântica e Linked Open Data da Universidade Federal
Rural do Rio de Janeiro (UFRRJ).

O Conecta Rural é um diretório demonstrativo com dois docentes e dois
discentes fictícios. O catálogo JSON alimenta as páginas HTML e o grafo
RDF. Seis consultas SPARQL demonstram vínculos acadêmicos, áreas,
projetos compartilhados e autoria de produções.

## Integrantes

- Lucas Batista Nunes
- Victor Hugo Tomaz Oliveira

## Endereços

- [Repositório](https://github.com/victorhtomaz/Conecta-Rural)
- [Site no GitHub Pages — URL prevista](https://victorhtomaz.github.io/Conecta-Rural/)
- [Grafo RDF em Turtle](docs/ontologia/dados.ttl)
- [Ontologia em OWL/RDF/XML](docs/ontologia/ontologia.owl)
- [Ontologia em Turtle](docs/ontologia/ontologia.ttl)
- [Perguntas, consultas e explicações](consultas/explicacoes.md)

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| [`proposta/`](proposta/) | Objetivo, requisitos e decisões do grupo. |
| [`documentacao/`](documentacao/) | Modelo conceitual, dicionário, ontologia, metadados e vocabulários. |
| [`exemplos/perfis/catalogo.json`](exemplos/perfis/catalogo.json) | Fonte estruturada dos perfis e entidades compartilhadas. |
| [`codigo-fonte/`](codigo-fonte/) | Gerador Python, templates Jinja2 e CSS. |
| [`ontologia/modelo.ttl`](ontologia/modelo.ttl) | Arquivo-fonte da ontologia de aplicação. |
| [`consultas/`](consultas/) | Seis consultas SPARQL e suas explicações. |
| [`docs/`](docs/) | Site gerado, arquivos RDF, consultas com `BASE` e resultados CSV. |

## Como reproduzir localmente

O roteiro foi testado com Python 3.12. As versões de Jinja2 e RDFLib
estão fixadas em `requirements.txt`.

Em um terminal, na raiz do repositório, execute:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

saida_local="$(mktemp -d)"
.venv/bin/python codigo-fonte/gerar.py \
  --base "http://localhost:8000/" \
  --saida "$saida_local"

cat "$saida_local/consultas/resultados/consulta05.csv"

.venv/bin/python -m http.server 8000 \
  --bind 127.0.0.1 \
  --directory "$saida_local"
```

Abra [o diretório local](http://localhost:8000/) e clique nos perfis.
Na página de Ana, siga o link em **Dados do perfil** para acessar
o recurso correspondente no Turtle.

O gerador executa as seis consultas sobre o `dados.ttl` que acabou
de gravar. A saída esperada é de 2, 1, 2, 3, 2 e 4 linhas,
respectivamente. A consulta 04 inclui Ana e João no Projeto Exemplo
de Dados Abertos. Na consulta 05, Rafael aparece como coautor da
publicação de 2024 e a publicação de 2022 tem a coluna `coautor` vazia.

Dentro de `saida_local`, o site começa em `index.html`, o grafo fica
em `ontologia/dados.ttl` e os CSVs em `consultas/resultados/`.
A pasta temporária preserva a versão preparada para publicação em `docs/`.

## Uso de inteligência artificial

Veja a [declaração de uso de IA](documentacao/uso-ia.md).