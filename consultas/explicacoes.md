# Perguntas de competência

Os resultados foram obtidos com RDFLib 7.5.0 executando SPARQL sobre `docs/ontologia/dados.ttl`. As consultas da pasta `docs/consultas/` incluem a diretiva `BASE` que resolve os IRIs relativos. Use os arquivos gerados para executar em outra ferramenta SPARQL 1.1. Nos exemplos parametrizados, altere o valor em `VALUES` para outra URI do catálogo.

## 1. Quais são os docentes cadastrados e seus respectivos departamentos ou unidades acadêmicas?

[SPARQL](../docs/consultas/consulta01.rq) · [Resultado CSV](../docs/consultas/resultados/consulta01.csv)

| Docente | Departamento |
| --- | --- |
| Ana da Silva | Departamento de Computação |
| Rafael Monteiro Duarte | Departamento de Matemática |

`ex:Docente` filtra os docentes. `foaf:name` traz seus nomes. O caminho `ex:departamento/rdfs:label` percorre a relação com o departamento e lê seu rótulo.

## 2. Quais discentes pertencem a determinado curso?

[SPARQL](../docs/consultas/consulta02.rq) · [Resultado CSV](../docs/consultas/resultados/consulta02.csv)

| Discente | Curso |
| --- | --- |
| João Pereira | Sistemas de Informação |

`ex:Discente` seleciona os perfis de estudantes e `ex:cursa` os liga ao recurso de curso escolhido. A consulta exibe a pessoa via `foaf:name` e o curso via `rdfs:label`.

## 3. Quais docentes atuam em determinada área de pesquisa?

[SPARQL](../docs/consultas/consulta03.rq) · [Resultado CSV](../docs/consultas/resultados/consulta03.csv)

| Docente | Área |
| --- | --- |
| Ana da Silva | Dados Abertos |
| Rafael Monteiro Duarte | Dados Abertos |

A consulta procura instâncias de `ex:Docente` com a relação `ex:area` para Dados Abertos. O filtro de idioma seleciona o `skos:prefLabel` em português.

## 4. Quais docentes e discentes participam de um mesmo projeto de pesquisa?

[SPARQL](../docs/consultas/consulta04.rq) · [Resultado CSV](../docs/consultas/resultados/consulta04.csv)

| Projeto | Docente | Discente |
| --- | --- | --- |
| Modelagem de Indicadores Abertos | Rafael Monteiro Duarte | Beatriz Campos Ribeiro |
| Projeto Exemplo de Dados Abertos | Ana da Silva | João Pereira |
| Projeto Exemplo de Dados Abertos | Rafael Monteiro Duarte | João Pereira |

A consulta usa `ex:Docente` e `ex:Discente` para identificar os dois
tipos de perfil. O caminho `ex:possuiParticipacao/ex:noProjeto` percorre
a entidade associativa `ex:ParticipacaoProjeto` (que também registra o
papel via `ex:papelNoProjeto`) e converge na mesma URI de projeto `?pj`
(a relação direta `ex:participaProjeto` continua disponível no grafo
como atalho). O padrão `?pj a ex:ProjetoPesquisa` restringe a consulta
aos projetos de pesquisa. `foaf:name` fornece os nomes das pessoas e
`rdfs:label` fornece o nome do projeto. `FILTER(?d != ?s)` exige duas
pessoas distintas. Cada linha representa um par de docente e discente no
mesmo projeto de pesquisa.

## 5. Quais publicações estão associadas a determinado docente e quem são seus coautores, quando essa informação estiver representada?

[SPARQL](../docs/consultas/consulta05.rq) · [Resultado CSV](../docs/consultas/resultados/consulta05.csv)

| Publicação de Ana da Silva | Ano | Coautor |
| --- | --- | --- |
| Exemplo de publicação sobre dados conectados | 2024 | Rafael Monteiro Duarte |
| Exemplo de estudo em representação do conhecimento | 2022 | Sem coautoria registrada |

`ex:Publicacao` restringe o tipo de produção e `ex:autor` liga a publicação à docente selecionada. `dct:title` e `dct:issued` mostram título e ano. `OPTIONAL` busca outras pessoas ligadas à mesma publicação, e o filtro interno exclui a própria docente. A segunda linha tem a variável de coautoria sem valor.

## 6. Quais pessoas estão vinculadas a uma unidade acadêmica específica, independentemente de serem docentes ou discentes?

[SPARQL](../docs/consultas/consulta06.rq) · [Resultado CSV](../docs/consultas/resultados/consulta06.csv)

| Pessoa | Unidade |
| --- | --- |
| Ana da Silva | Instituto de Ciências Exatas |
| Beatriz Campos Ribeiro | Instituto de Ciências Exatas |
| João Pereira | Instituto de Ciências Exatas |
| Rafael Monteiro Duarte | Instituto de Ciências Exatas |

`ex:unidade` tem domínio `ex:Pessoa`, superclasse de docente e discente. A consulta liga as pessoas pelo vínculo direto com a URI do Instituto de Ciências Exatas. Como usa a propriedade comum, funciona sem filtrar tipos acadêmicos nem executar inferência.
