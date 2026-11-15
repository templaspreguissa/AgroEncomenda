<div align="center">

# 🌾 AgroEncomenda

**Do produtor para o comércio e para a sua mesa.**

Protótipo acadêmico de uma plataforma de conexão entre produtores rurais, comércios e consumidores de Uberaba e região do Triângulo Mineiro.

**HTML5 · CSS3 · JavaScript · Python (Flask) · SQLite · Licença MIT**

[Sobre](#sobre-o-projeto) · [Funcionalidades](#funcionalidades) · [Executar](#como-executar) · [Documentação](#documentação) · [Contribuir](CONTRIBUTING.md)

</div>

> **Status: demonstração acadêmica.** Contas, pedidos, perguntas e encomendas ficam salvos num banco SQLite pelo backend em Python. As respostas dos produtores, o pagamento e a entrega continuam simulados: o sistema não realiza vendas, pagamentos ou entregas reais.

## Sumário

- [Sobre o projeto](#sobre-o-projeto)
- [Público-alvo](#público-alvo)
- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Como executar](#como-executar)
- [Roteiro rápido de demonstração](#roteiro-rápido-de-demonstração)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Arquitetura e dados](#arquitetura-e-dados)
- [Documentação](#documentação)
- [Limitações atuais](#limitações-atuais)
- [Próximos passos sugeridos](#próximos-passos-sugeridos)
- [Contribuição e autoria](#contribuição-e-autoria)
- [Licença](#licença)

## Sobre o projeto

O AgroEncomenda foi desenvolvido como trabalho A3 de Projeto e Engenharia de Software. Sua proposta é aproximar quem produz alimentos de quem deseja comprar para consumo próprio ou abastecer um comércio.

O protótipo apresenta produtos, vitrines de produtores, preços de varejo e atacado, encomendas publicadas por comércios e propostas de negociação. O pagamento e a logística fazem parte da representação do acordo direto entre as partes; não há intermediação financeira implementada.

### Objetivos

- Dar visibilidade aos produtos e produtores da região.
- Facilitar a consulta de preços, quantidades e modalidades de retirada ou entrega.
- Demonstrar a negociação de pedidos e o atendimento a encomendas.
- Aplicar conceitos de interface web, requisitos, modelagem relacional e uma API simples.

## Público-alvo

| Perfil | Uso previsto na proposta |
| --- | --- |
| Produtor | Apresentar produtos, ver preços de loja e enviar propostas para encomendas. |
| Comércio | Ver preços de loja, publicar encomendas e escolher a melhor proposta. |
| Consumidor | Consultar produtos e negociar compras diretamente com produtores. |

Os três perfis são escolhidos no cadastro. Os catálogos e vitrines são pré-carregados; criar uma conta não publica uma nova vitrine ou produto.

## Funcionalidades

| Recurso | Situação no protótipo |
| --- | --- |
| Página inicial | Apresentação, indicadores e quadro de preços a partir dos dados de exemplo. |
| Catálogo de produtos | Seis produtos com preço, unidade, quantidade, origem, categoria e inspeção. |
| Preços de loja | O botão "Ver preços de loja" só aparece para contas de produtor ou de comércio. |
| Detalhes do produto | Informações do produtor e acesso às ações de pedido e pergunta. |
| Produtores e vitrines | Três produtores de exemplo. Na vitrine, clicar num produto abre direto a página de compra. |
| Página de compra | Etapas (produto escolhido → seu pedido → acompanhar). Quem não tem conta cria uma e volta para a mesma compra. |
| Cadastro e login | Contas salvas no banco, com senha guardada só como hash. O município segue o formato Cidade/UF (ex: Uberaba/MG). |
| Simular uma compra | Depois de enviar, mostra uma linha do tempo: pedido enviado → aceito → pagamento → a caminho → entregue. |
| Encomendas | Só comércio publica, só produtor envia proposta. O comércio aceita uma proposta no painel, a encomenda fecha e as outras são recusadas. |
| Acompanhamento | Evolução dos estados da proposta no painel, mantida depois de recarregar a página. |
| Perguntas | Envio ao produtor e resposta automática de demonstração. |
| Interface adaptável | CSS com ajustes para telas menores e preferência por movimento reduzido. |

## Tecnologias

| Tecnologia | Aplicação |
| --- | --- |
| HTML5 | Estrutura das telas e formulários. |
| CSS3 | Identidade visual, grades, componentes e responsividade. |
| JavaScript puro | Navegação, renderização, validações, simulações e chamadas à API. |
| Python 3 + Flask | Backend: serve o site e a API JSON em `/api`. |
| SQLite | Banco de dados local (`backend/agro.db`), criado na primeira execução. |
| Google Fonts | Fontes Fraunces e Figtree; o carregamento depende de conexão. |
| Git e GitHub | Versionamento e distribuição do projeto. |

Não há framework de front, etapa de build nem banco externo. A única dependência é o Flask (`backend/requirements.txt`).

## Como executar

### Opção 1 — com o backend (recomendado)

Pré-requisito: Python 3.10 ou mais novo. Na raiz do projeto:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
python backend/app.py
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). O banco `backend/agro.db` é criado sozinho, já com os produtos, produtores e a encomenda de demonstração. Para recomeçar do zero, apague esse arquivo. Para encerrar, pressione `Ctrl+C`.

No Linux ou macOS, use `python3 -m venv .venv` e `source .venv/bin/activate`.

Para testar a API:

```powershell
cd backend
python teste_api.py
```

### Opção 2 — só no navegador, sem backend

Abra `src/index.html` no navegador. O site funciona com os dados de demonstração, mas nada fica salvo e o login não confere contas.

### Obter a versão do GitHub

```bash
git clone https://github.com/templaspreguissa/AgroEncomenda.git
cd AgroEncomenda
```

## Roteiro rápido de demonstração

1. Na tela **Produtos**, clique em **Simular uma compra**.
2. O sistema cria um visitante demonstrativo e abre a página de compra de um produto.
3. Informe quantidade, preço e uma data futura e envie o pedido.
4. Acompanhe a linha do tempo na própria página. Uma oferta de pelo menos 85% do preço de referência é aceita e avança por **Aceita**, **Pagamento combinado**, **A caminho** e **Entregue** em cerca de 16 segundos.
5. Para observar uma recusa, envie uma nova oferta abaixo desse limite.
6. Crie uma conta de **comércio**, publique uma encomenda em **Encomendas**. Em outra janela anônima, crie uma conta de **produtor** e envie uma proposta. De volta ao comércio, aceite a proposta em **Meu Painel**.
7. Abra uma vitrine, envie uma pergunta com pelo menos cinco caracteres e confira a resposta automática no painel após cerca de seis segundos.

Use informações fictícias. Consulte o [roteiro de verificação manual](docs/TESTES.md) para outros cenários.

## Estrutura do repositório

```text
AgroEncomenda/
├── README.md                   # Apresentação e guia principal
├── LICENSE                     # Licença MIT
├── CONTRIBUTING.md             # Orientações de contribuição
├── src/                        # Front-end (servido pelo backend)
│   ├── index.html              # Telas e formulários
│   ├── style.css               # Estilos e responsividade
│   ├── script.js               # Dados, lógica, simulações e chamadas à API
│   └── README.md               # Guia local de execução
├── backend/                    # Backend em Python
│   ├── app.py                  # Flask: site + API JSON em /api
│   ├── schema.sql              # Tabelas do banco SQLite
│   ├── requirements.txt        # Dependência (Flask)
│   └── teste_api.py            # Testes automáticos da API
├── docs/
│   ├── ARQUITETURA.md          # Organização do código e modelo de dados
│   └── TESTES.md               # Roteiro manual e resultados esperados
└── AgroEncomenda/              # Diagramas e documentação acadêmica
    ├── Diagrama de caso de uso.jpg
    ├── Entidade de Relacionamento.jpg
    ├── Dicionário de Dados.pdf
    ├── Documentação Banco de Dados AgroEncomenda.pdf
    ├── Modelo Relacional + Normalização (3FN).pdf
    └── agroencomenda-todas-as-paginas (1).pdf
```

## Arquitetura e dados

O backend em Flask serve a pasta `src/` e uma API JSON em `/api`, na mesma origem. O front carrega os dados da API ao abrir. Se a API não responder (arquivo aberto direto do disco), usa os dados de exemplo do `script.js`.

```mermaid
flowchart LR
    U[Usuário] --> H[Interface HTML e CSS]
    H <--> J[JavaScript: navegação e validações]
    J <--> A[API Flask /api]
    A <--> B[(SQLite)]
    J --> T[Temporizadores de simulação]
    T --> H
```

| Rota | Para quê |
| --- | --- |
| `GET /api/produtos`, `/api/produtores`, `/api/encomendas` | Catálogo |
| `POST /api/cadastro`, `/api/entrar`, `/api/sair` · `GET /api/eu` | Conta e sessão |
| `GET/POST /api/propostas` · `PATCH /api/propostas/<id>` | Pedidos e andamento da simulação |
| `GET/POST /api/perguntas` · `PATCH /api/perguntas/<id>` | Perguntas ao produtor |
| `POST /api/encomendas` (comércio) | Publicar encomenda |
| `POST /api/encomendas/<id>/propostas` (produtor) | Enviar proposta |
| `GET /api/encomendas/minhas` · `POST /api/encomendas/<id>/aceitar/<proposta>` (comércio) | Ver e aceitar propostas |

Tabelas do banco (`backend/schema.sql`): **usuario, produtor, produto, encomenda, proposta e pergunta**. Mais detalhes e o que ainda falta conciliar com os PDFs estão em [Arquitetura](docs/ARQUITETURA.md).

## Documentação

| Material | Conteúdo |
| --- | --- |
| [Diagrama de caso de uso](AgroEncomenda/Diagrama%20de%20caso%20de%20uso.jpg) | Representação dos atores e casos de uso. |
| [Diagrama de entidades e relacionamentos](AgroEncomenda/Entidade%20de%20Relacionamento.jpg) | Representação visual da modelagem. |
| [Dicionário de dados](AgroEncomenda/Dicion%C3%A1rio%20de%20Dados.pdf) | Campos, obrigatoriedade e descrições. |
| [Documentação do banco](AgroEncomenda/Documenta%C3%A7%C3%A3o%20Banco%20de%20Dados%20AgroEncomenda.pdf) | Tabelas, tipos, chaves e relacionamentos. |
| [Modelo relacional e 3FN](AgroEncomenda/Modelo%20Relacional%20%2B%20Normaliza%C3%A7%C3%A3o%20%283FN%29.pdf) | Mapeamento relacional e critérios de normalização. |
| [Apresentação das telas](AgroEncomenda/agroencomenda-todas-as-paginas%20%281%29.pdf) | Registro visual de 12 páginas da demonstração. |

## Limitações atuais

- Aceitação, recusa, respostas às perguntas e entrega dos pedidos feitos a produtos são simulações por temporizadores. Só as propostas para encomendas publicadas por comércios dependem de uma pessoa de verdade aceitar.
- Publicação de novos produtos e criação de vitrines ainda não têm fluxo implementado.
- Recuperação de senha, Termos de Uso, Política de Privacidade e o link de código no rodapé usam links de preenchimento (`#`).
- Informações de inspeção e abrangência de venda são dados demonstrativos, sem validação externa.
- O banco SQLite é local e pensado para demonstração, sem migrações.
- As tabelas do backend ainda não seguem exatamente as sete entidades dos PDFs (veja [Arquitetura](docs/ARQUITETURA.md)).

## Próximos passos sugeridos

Esta lista é uma proposta de evolução, não um compromisso de entrega.

- [x] Implementar API e banco relacional.
- [x] Implementar autenticação e autorização por perfil.
- [x] Persistir pedidos, propostas e perguntas.
- [x] Publicar encomendas e escolher propostas.
- [ ] Consolidar requisitos e padronizar o dicionário de dados com o `schema.sql`.
- [ ] Criar operações de cadastro, edição e exclusão de produtos e vitrines.
- [ ] Substituir as respostas automáticas por ações reais dos produtores.
- [ ] Implementar busca e filtros de localização e categoria.
- [ ] Completar os links e páginas ainda ilustrativos.
- [ ] Ampliar a acessibilidade e os testes automatizados dos fluxos.

## Contribuição e autoria

Consulte [CONTRIBUTING.md](CONTRIBUTING.md) para propor melhorias e relatar problemas.

Repositório principal do projeto: [templaspreguissa/AgroEncomenda](https://github.com/templaspreguissa/AgroEncomenda). O desenvolvimento e a colaboração da equipe são centralizados aqui.

Contexto acadêmico: **Trabalho A3 de Projeto e Engenharia de Software**.

### Integrantes da equipe

| Nome completo | RA |
| --- | --- |
| João Augusto | 32614169 |
| Arthur Kyldare | 326126974 |
| Sophia Dionisio | 326214807 |
| Mateus Henrique Silva Dutra | 326125906 |

## Licença

Distribuído sob a [licença MIT](LICENSE).
