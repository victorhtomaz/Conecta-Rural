# Ontologia de perfis acadêmicos

A [fonte Turtle](../ontologia/modelo.ttl) é compilada em [OWL/RDF/XML](../docs/ontologia/ontologia.owl) e [OWL/Turtle](../docs/ontologia/ontologia.ttl). As duas serializações descrevem o mesmo vocabulário. O [grafo de dados](../docs/ontologia/dados.ttl) contém as instâncias do catálogo.

## Diagrama da ontologia de aplicação

```mermaid
flowchart LR
    Docente -->|subclasse de| Pessoa
    Discente -->|subclasse de| Pessoa
    Pessoa -->|ex:instituicao| Instituicao
    Pessoa -->|ex:unidade| UnidadeAcademica
    Docente -->|ex:departamento| Departamento
    Discente -->|ex:cursa| Curso
    Departamento -->|org:subOrganizationOf| UnidadeAcademica
    UnidadeAcademica -->|org:unitOf| Instituicao
    Curso -->|ex:unidadeDoCurso| UnidadeAcademica
    Pessoa -->|ex:area| Area
    Pessoa -->|ex:participaProjeto| Projeto
    ProjetoPesquisa -->|subclasse de| Projeto
    Publicacao -->|subclasse de| Producao
    TrabalhoAcademico -->|subclasse de| Producao
    Producao -->|ex:autor| Pessoa
    Pessoa -->|ex:termoVinculo| ConceitoSKOS["skos:Concept"]
    Pessoa -->|ex:possuiParticipacao| ParticipacaoProjeto
    ParticipacaoProjeto -->|ex:noProjeto| Projeto
    ParticipacaoProjeto -->|ex:papelNoProjeto| ConceitoSKOS
```

Na demonstração, o vínculo atual aparece como relações diretas da
pessoa para a instituição, a unidade e o departamento ou curso.
`ex:instituicao`, `ex:unidade` e `ex:departamento` especializam
`org:memberOf`. A matrícula usa `ex:cursa`. O modelo conceitual mais
amplo também prevê vínculo qualificado, com papel e período.

As tabelas abaixo registram as hierarquias e as propriedades da
ontologia, incluindo as relações de formação, disciplinas e grupos.

## Classes e hierarquias

| Classe local | Classe superior declarada | Significado |
| --- | --- | --- |
| `Pessoa` | `foaf:Person` | Pessoa representada no diretório |
| `Docente` | `ex:Pessoa` | Pessoa que atua na docência |
| `Discente` | `ex:Pessoa` | Pessoa matriculada em curso |
| `Instituicao` | `org:FormalOrganization` | Universidade ou instituição de ensino |
| `UnidadeAcademica` | `org:OrganizationalUnit` | Unidade que agrega departamentos e cursos |
| `Departamento` | `org:OrganizationalUnit` | Departamento vinculado a uma unidade |
| `Curso` | — | Programa de formação |
| `Disciplina` | — | Componente curricular |
| `Area` | `skos:Concept` | Tema de atuação ou interesse |
| `Projeto` | — | Iniciativa acadêmica cadastrada no diretório |
| `ProjetoPesquisa` | `ex:Projeto` | Projeto marcado com `pesquisa: true` no catálogo |
| `GrupoPesquisa` | `org:Organization` | Coletivo de pesquisa |
| `Formacao` | — | Registro de formação relacionado a uma pessoa |
| `Producao` | — | Obra acadêmica com autoria registrada |
| `Publicacao` | `ex:Producao` | Produção apresentada como publicação |
| `TrabalhoAcademico` | `ex:Producao` | Produção como protótipo, apresentação ou trabalho de curso |
| `ParticipacaoProjeto` | — | Participação de uma pessoa em um projeto para a qual há um papel registrado |

## Propriedades de objeto

Classes sem prefixo na tabela pertencem ao namespace `ex:`.

| Propriedade | Domínio | Alcance | Alinhamento ou função |
| --- | --- | --- | --- |
| `ex:instituicao` | Pessoa | Instituicao | `rdfs:subPropertyOf org:memberOf` |
| `ex:unidade` | Pessoa | UnidadeAcademica | `rdfs:subPropertyOf org:memberOf` |
| `ex:departamento` | Docente | Departamento | `rdfs:subPropertyOf org:memberOf` |
| `ex:cursa` | Discente | Curso | Matrícula atual |
| `ex:unidadeDoCurso` | Curso | UnidadeAcademica | Unidade responsável |
| `ex:area` | Pessoa | Area | `rdfs:subPropertyOf dct:subject` |
| `ex:leciona` | Docente | Disciplina | Disciplina lecionada |
| `ex:estuda` | Discente | Disciplina | Disciplina estudada |
| `ex:participaProjeto` | Pessoa | Projeto | Participação declarada no projeto |
| `ex:participaGrupo` | Pessoa | GrupoPesquisa | `rdfs:subPropertyOf org:memberOf` |
| `ex:autor` | Producao | Pessoa | `rdfs:subPropertyOf dct:creator` |
| `ex:formacao` | Pessoa | Formacao | Registro de formação |
| `ex:instituicaoFormadora` | Formacao | Instituicao | Organização em que a formação foi cursada |
| `ex:termoVinculo` | Pessoa | `skos:Concept` | Classificação do vínculo atual |
| `ex:possuiParticipacao` | Pessoa | ParticipacaoProjeto | Liga a pessoa ao registro de participação |
| `ex:noProjeto` | ParticipacaoProjeto | Projeto | Identifica o projeto da participação |
| `ex:papelNoProjeto` | ParticipacaoProjeto | `skos:Concept` | Identifica o papel naquele projeto |

O vínculo entre unidade acadêmica e instituição usa `org:unitOf` (aderente ao alcance `org:FormalOrganization`), enquanto o vínculo hierárquico entre departamento e unidade acadêmica usa `org:subOrganizationOf`. A direção é sempre da subunidade para a organização superior. A página e a pessoa usam `foaf:page` e `foaf:primaryTopic`, respectivamente da pessoa para o documento e do documento para seu assunto principal. Os metadados de publicação do conjunto de dados utilizam `dcat:Dataset` e `dcat:Distribution` com `dcterms:source`, `dcterms:modified`, `dcterms:license` e `dcterms:conformsTo`. Para interligação externa (LOD), `id:ufrrj` usa `owl:sameAs` para o item correspondente no Wikidata (`Q7834196`) e as áreas temáticas usam `rdfs:seeAlso` para os conceitos no Wikidata (`Q54837`, `Q309901` e `Q11660`).

## Propriedades de dados

| Propriedade | Domínio | Alcance |
| --- | --- | --- |
| `ex:cargo` | Docente | `rdf:langString` |
| `ex:atividade` | Pessoa | `rdf:langString` |
| `ex:ingresso` | Discente | `xsd:gYear` |
| `ex:anoConclusao` | Formacao | `xsd:gYear` |

Rótulos, nomes e metadados usam propriedades reutilizadas, documentadas no [dicionário](dicionario-dados.md).

## Axiomas e regras de aplicação

- `Docente ⊑ ∃ departamento.Departamento`: para todo docente existe pelo menos um departamento de vínculo.
- `Discente ⊑ ∃ cursa.Curso`: para todo discente existe pelo menos um curso.
- `Producao ⊑ ∃ autor.Pessoa`: toda produção tem pelo menos um autor.
  O gerador exige pelo menos uma referência válida de pessoa na lista `autores`.
  Uma lista com um autor representa uma obra com um único autor registrado.
- Docente e Discente podem se sobrepor em um grafo mais amplo, por exemplo para uma pessoa que leciona e também cursa uma pós-graduação. O catálogo atual armazena um tipo por perfil.
- Domínio e alcance permitem inferir tipos. Por exemplo, `ex:participaProjeto` implica que o sujeito é `ex:Pessoa` e o objeto é `ex:Projeto`.
- OWL usa a hipótese de mundo aberto. Uma restrição existencial expressa que há algum valor compatível e admite informação ainda desconhecida. A presença da chave e a coerência de curso, departamento, unidade e instituição são verificadas no JSON pelo gerador.
- As consultas operam sobre as triplas explícitas do arquivo publicado. A consulta sobre unidade usa o vínculo direto declarado, com a coerência verificada contra a unidade do curso ou departamento.
