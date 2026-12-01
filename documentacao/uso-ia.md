# Declaração de uso de inteligência artificial

## Ferramenta e finalidade

O grupo utilizou o Codex (OpenAI) e o Antigravity como apoio à revisão do projeto,
à elaboração de trechos de código e documentação e à preparação
de testes reproduzíveis. O assistente foi usado para comparar o que
estava documentado com o comportamento do gerador e os dados produzidos.

## Pedidos e partes afetadas

| Síntese do pedido ao Codex | Partes afetadas |
| --- | --- |
| Conferir os quatro perfis e demonstrar que um novo perfil pode ser gerado alterando somente o catálogo. | Catálogo JSON, templates HTML e roteiro de teste com um quinto perfil temporário. |
| Completar a ontologia, documentar as restrições e conferir a correspondência entre o site e o RDF. | `ontologia/modelo.ttl`, `codigo-fonte/gerar.py` e documentação da ontologia. Após um erro reportado no terminal, o Codex corrigiu diretamente a indentação do bloco que classifica projetos de pesquisa. |
| Revisar as consultas sobre projeto compartilhado e publicação sem coautor registrado. | Consulta 04, explicações das consultas e comandos de comparação com os CSVs. |
| Registrar as escolhas de FOAF, W3C ORG, Dublin Core e SKOS e representar os termos institucionais. | Pesquisa de vocabulários, metadados, ontologia e exportação dos termos de vínculo e dos papéis em projetos. |
| Acrescentar à documentação o recorte que foi implementado. | Proposta, modelo conceitual e dicionário de dados. |
| Preparar a publicação e os comandos para o avaliador reproduzir o trabalho. | Roteiro do GitHub Pages, teste sobre o Turtle baixado e instruções do README. |
| Auditar a consistência entre ontologia, grafo RDF, catálogo JSON, HTML, consultas e documentação, e aplicar as correções planejadas. | `ontologia/modelo.ttl` (`org:FormalOrganization` e `rdfs:label`), `exemplos/perfis/catalogo.json` (`papeisProjeto` para discentes, SKOS e Wikidata `Q7834196`), `codigo-fonte/gerar.py` (`org:subOrganizationOf`, `owl:sameAs`, fontes dinâmicas e JSON-LD), templates HTML, `consultas/consulta04.rq`, documentação (`vocabularios.md`, `ontologia.md`, `metadados.md`, `dicionario-dados.md`, `modelo-conceitual.md`, `proposta/*`) e regeneração de `docs/` com a URL pública do GitHub Pages. |

## Verificações realizadas

- A geração local foi executada com o catálogo de entrega. Foram
  conferidos dois perfis docentes e dois discentes. Uma cópia
  temporária com um quinto perfil foi usada para testar o gerador.
- Os arquivos OWL/RDF/XML e Turtle da ontologia foram carregados e
  comparados. Também foram conferidos os recursos RDF dos quatro
  perfis, seus vínculos, projetos e produções.
- As seis consultas foram reexecutadas sobre o `dados.ttl` e seus
  resultados foram comparados com os CSVs. Foram verificados o
  projeto compartilhado e a publicação com coautor em branco.
- O grafo foi conferido quanto às cinco áreas, aos 15 termos
  institucionais, aos quatro vínculos classificados, aos seis
  registros de papel em projeto (docentes e discentes) e às quatro
  interligações externas no Wikidata (`owl:sameAs` na UFRRJ `Q7834196` e
  `rdfs:seeAlso` nas áreas).
- A geração publicada em `docs/` com a URL pública do GitHub Pages e a
  geração local descrita no README foram validadas quanto à ausência de
  URIs `localhost` em `docs/`, isomorfismo OWL/Turtle, aderência de
  domínios/alcances e parsing dos blocos JSON-LD embutidos nos perfis.

A responsabilidade pela revisão final do código, pela documentação
entregue e pela interpretação dos resultados é do grupo.