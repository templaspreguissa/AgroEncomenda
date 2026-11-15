# Roteiro de verificação

Há duas formas de verificar: os testes automáticos da API e o roteiro manual no navegador.

## Testes automáticos da API

```powershell
cd backend
python teste_api.py
```

Usam um banco temporário e conferem cadastro, login, tipo da conta, senha guardada só como hash, permissões por perfil (consumidor não publica encomenda, só produtor propõe) e o aceite que fecha a encomenda. O resultado esperado é `Todos os testes da API passaram.`

## Preparação do roteiro manual

1. Rode o backend conforme o [README](../README.md#como-executar) e abra <http://127.0.0.1:5000>.
2. Use dados fictícios, como `demo@example.com` e uma senha demonstrativa com pelo menos oito caracteres.
3. Abra o console do navegador para acompanhar possíveis erros.
4. Para cenários com dois perfis ao mesmo tempo, use uma janela anônima para a segunda conta.
5. Para voltar ao estado inicial, pare o servidor, apague `backend/agro.db` e ligue de novo.

## Cenários

| ID | Ação | Resultado esperado |
| --- | --- | --- |
| 01 | Abrir a página inicial. | Exibir 3 produtores, 6 produtos, 3 municípios e 1 encomenda aberta. |
| 02 | Abrir Produtos sem login. | Título "Produtos". O botão "Ver preços de loja" não aparece. Ovos caipira com inspeção "Todo o Brasil". |
| 03 | Entrar como produtor ou comércio e alternar o preço de loja. | O botão aparece e mostra atacado e mínimo quando disponíveis. O morango aparece como "Indisponível para lojas". |
| 04 | Entrar como consumidor e abrir Produtos. | O botão "Ver preços de loja" não aparece. |
| 05 | Abrir uma vitrine e clicar num produto. | Abrir a página de compra na etapa "Seu pedido", com o link "Ver mais produtos de …". |
| 06 | Fazer o cenário 05 sem login e criar uma conta. | Depois do cadastro, voltar direto para a compra do mesmo produto. |
| 07 | Abrir o cadastro. | Município vazio, com "Ex: Uberaba/MG" como exemplo. Um valor fora do formato Cidade/UF é recusado. |
| 08 | Cadastrar senhas diferentes. | Exibir aviso de divergência. |
| 09 | Cadastrar o mesmo e-mail duas vezes. | Recusar o segundo cadastro. |
| 10 | Entrar com senha errada. | Recusar o login. |
| 11 | Clicar em Simular uma compra e enviar o pedido. | Mostrar a linha do tempo até "Entregue" em cerca de 16 segundos. |
| 12 | Repetir com uma oferta abaixo de 85% do preço. | Recusa após cerca de 5 segundos. |
| 13 | Informar quantidade acima do estoque ou abaixo do mínimo do atacado. | Impedir o envio. |
| 14 | Como comércio, publicar uma encomenda. | A encomenda aparece na lista e no painel, em "Minhas encomendas". |
| 15 | Como produtor, enviar proposta para essa encomenda. | A proposta aparece no painel como "Aguardando o comprador escolher". |
| 16 | Como consumidor, abrir a mesma encomenda. | Aviso "Só contas de produtor enviam propostas." |
| 17 | Como comércio, aceitar a proposta no painel. | Encomenda "Fechada", proposta "Aceita". O produtor vê "Aceita" ao recarregar. |
| 18 | Enviar uma pergunta válida pela vitrine. | Pergunta e resposta automática no painel após cerca de 6 segundos. |
| 19 | Recarregar a página logado. | Continuar logado, com pedidos, perguntas e encomendas no painel. |
| 20 | Sair da conta pelo cabeçalho e pelo painel. | Os dois botões encerram a sessão e voltam ao início. |
| 21 | Abrir `src/index.html` direto do disco. | O site funciona com os dados de exemplo, sem salvar nada. |
| 22 | Navegar pelos cartões de produtos com Tab e Enter ou Espaço. | Abrir o detalhe do cartão selecionado. |
| 23 | Conferir telas ampla e estreita (375 px), incluindo a página de compra. | Sem sobreposição nem rolagem horizontal. |

## Recursos ainda incompletos

Os links de recuperação de senha e do rodapé são ilustrativos. O cadastro de novos produtos e vitrines não tem fluxo implementado. Essas limitações estão registradas no README e não devem ser apresentadas como funcionalidades concluídas.

## Registro de execução

Ao executar o roteiro, registre data, navegador, cenário, resultado observado e evidência. Separe os cenários aprovados, reprovados e não executados. Para problemas, inclua passos de reprodução no relato da issue.
