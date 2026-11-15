# Arquitetura e modelo de dados

## Implementação atual

O front utiliza um único documento HTML com várias seções. A função `navegarPara` alterna sua visibilidade e chama as rotinas de renderização correspondentes. O backend em Flask serve esses arquivos e uma API JSON em `/api`, na mesma origem.

| Arquivo | Responsabilidade |
| --- | --- |
| `src/index.html` | Estrutura das telas, formulários, navegação, modal e área de avisos. |
| `src/style.css` | Cores, tipografia, componentes, grades e regras responsivas. |
| `src/script.js` | Dados de exemplo, estado, eventos, validações, respostas simuladas e chamadas à API. |
| `backend/app.py` | Rotas da API, sessão, validações, permissões por perfil e carga inicial do banco. |
| `backend/schema.sql` | Tabelas `usuario`, `produtor`, `produto`, `encomenda`, `proposta` e `pergunta`. |
| `backend/teste_api.py` | Testes automáticos da API com um banco temporário. |

## Backend e banco

- **Sessão:** cookie do Flask (`HttpOnly`), com a chave em `AGRO_SECRET_KEY` ou gerada a cada início. O caminho do banco pode ser trocado com `AGRO_DATABASE`.
- **Senhas:** guardadas só como hash (`werkzeug.security`).
- **Permissões:** a API devolve 401 sem login e 403 para o perfil errado. Só comércio publica encomenda, só produtor envia proposta para encomenda, e só o dono da encomenda aceita uma proposta.
- **Carga inicial:** com o banco vazio, o backend grava os mesmos produtos, produtores e a encomenda de exemplo do `script.js`.
- **Simulações:** as respostas automáticas continuam no `script.js`. O status que elas produzem é enviado à API (`PATCH`), para o painel continuar igual depois de recarregar. Só propostas simuladas aceitam esse `PATCH`.

## Estado no navegador

| Identificador | Papel |
| --- | --- |
| `produtos`, `produtores`, `encomendas` | Catálogos e encomendas, vindos da API ou dos dados de exemplo. |
| `usuarioAtual` | Conta logada (ou o visitante da simulação). |
| `backendAtivo` | Indica se a API respondeu ao abrir o site. |
| `precosLojaVisiveis` | Alternância da visualização de preços (só produtor e comércio). |
| `produtoSelecionado`, `encomendaSelecionada`, `produtorSelecionado` | Contexto da tela aberta. |
| `compraOrigem`, `compraPendente`, `modoSimulacao` | Página de compra: de onde veio, compra a retomar após o login e simulação em andamento. |
| `minhasPropostas`, `minhasPerguntas`, `minhasEncomendas` | Itens do painel, carregados da API quando ela existe. |
| `perguntaContexto` | Produtor, produto e origem da pergunta em edição. |

Sem o backend, recarregar a página recria o estado inicial.

## Regras de simulação

- O pedido de produto valida quantidade mínima, limite da quantidade disponível, valor positivo e presença da data. O formulário também define uma data mínima para o dia seguinte.
- A proposta de produto é aceita se o valor unitário atingir pelo menos 85% do preço usado como referência, seja varejo ou atacado.
- A simulação aceita passa por `Aceita` aos 4 segundos, `Pagamento combinado` aos 8, `A caminho` aos 12 e `Entregue` aos 16.
- A recusa ocorre após 5 segundos quando a oferta fica abaixo do limite.
- A proposta para a encomenda pré-carregada incrementa seu contador e segue o fluxo de aceitação automática. Propostas para encomendas publicadas por comércios não são simuladas: aguardam o comércio aceitar no painel.
- A pergunta exige pelo menos cinco caracteres e recebe resposta predefinida após 6 segundos.

Esses tempos são atrasos programados com `setTimeout`; a execução pode variar conforme o navegador. Não representam processamento remoto.

## Modelo relacional proposto

Os PDFs documentam as seguintes entidades para uma implementação futura:

| Entidade | Função | Referências principais |
| --- | --- | --- |
| Usuario | Cadastro e perfil | Sem chave estrangeira principal no modelo apresentado. |
| Vitrine | Apresentação e logística do produtor | `usuario_id` → Usuario. |
| Categoria | Classificação e safra | Referenciada por Produto e Encomenda. |
| Produto | Item ofertado | `vitrine_id` → Vitrine; `categoria_id` → Categoria. |
| Encomenda | Demanda do comprador | `comprador_id` → Usuario; `categoria_id` → Categoria. |
| Proposta | Oferta para atender uma encomenda | `encomenda_id` → Encomenda; `vendedor_id` → Usuario. |
| Mensagem | Comunicação entre usuários | Remetente e destinatário → Usuario; `produto_id` → Produto. |

Todas apresentam `id` como chave primária nos documentos. A normalização descrita separa usuários e categorias para reduzir repetição e dependências entre atributos não-chave.

O `backend/schema.sql` é uma primeira versão executável, mais próxima do protótipo do que dos PDFs: não tem as tabelas Vitrine, Categoria e Mensagem (a categoria é um texto no produto, e a vitrine fica na tabela `produtor`), e a tabela `proposta` serve tanto ao pedido de produto quanto à proposta para encomenda (`encomenda_id` vazio no primeiro caso).

## Pontos a conciliar antes de implementar o banco

1. **Vitrine no dicionário:** o resumo de atributos repete campos de usuário. Os demais documentos descrevem `usuario_id`, apresentação e opções de atendimento. É necessário definir uma versão canônica.
2. **Nomenclatura:** aparecem variações como `preco_oferecido`/`preco_unit`, `quantidade`/`qtd_oferecida` e `prazo`/`prazo_limite`. Escolher nomes únicos para API e banco.
3. **Compra direta:** o modelo Proposta dos PDFs referencia uma encomenda, mas a interface também cria propostas diretamente para produtos. O modelo precisa representar os dois fluxos sem confundi-los.
4. **Estados:** os PDFs descrevem principalmente pendente, aceita e recusada; o protótipo acrescenta pagamento combinado, a caminho e entregue. Definir se são estados de proposta, pedido ou entrega.
5. **Campo não persistido:** as observações do pedido de produto aparecem no formulário, mas não são enviadas nem guardadas. A mensagem da proposta para encomenda já é salva.
6. **Identificação:** alguns vínculos do protótipo ainda usam nomes de produtores. Uma versão final deve estabelecer relações por identificadores.

Consulte os [documentos do projeto](../README.md#documentação) para comparar o modelo completo.

## Organização do projeto

O código HTML, CSS e JavaScript fica em `src/` e o backend em `backend/`. Os diagramas e PDFs estão em `AgroEncomenda/`, e os guias técnicos em `docs/`. Este repositório centraliza o desenvolvimento e a documentação da equipe. O roteiro de testes descreve verificações a executar; não equivale a uma homologação funcional em navegador.
