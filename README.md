# C216

Repositório para a matéria C216.

## Como executar

```bash
make up-build
```

Levanta os containers necessários para executar a aplicação.

## Importação de produtos

Na tela inicial, use **Importar planilha** e selecione um arquivo `.xlsx`. A primeira aba deve ter uma linha de cabeçalho com `Nome`, `Lote`, `Data de fabricação`, `Data de validade`, `Preço` e `Estoque atual`. `Tags` é opcional; se houver mais de uma, separe-as por vírgula ou ponto e vírgula. Fotos também são opcionais.

A importação valida todas as linhas antes de salvar; se houver erro, nenhum produto do arquivo é inserido. Linhas de resumo `TOTAL` e `TOTAL GERAL` são ignoradas. Cada importação cria novos registros, então importar o mesmo arquivo novamente duplicará os produtos.

Existe na raiz do projeto um exemplo utilizavel da tabela

## Sobre o projeto

O projeto é um sistema de supervisão de inventário de supermercado, a ideia é tem um ambiente de cadastro de produtos que aponte os produtos vencidos e que tenha um fluxo simples porém efetivo.

## Funcionalidades

- Cadastro, consulta, edição e exclusão de produtos.
- Gerenciamento de tags para categorização de produtos.
- Associação de múltiplas tags a um produto.
- Pesquisa e filtragem de produtos.
- Identificação de produtos vencidos.
- Controle de quantidade em estoque.
- Importação de produtos por meio de planilhas.
- Persistência dos dados em banco de dados relacional.

## Pré-requisitos
- Git
- Docker
- Docker Compose
- Make
- Python 3.13
- Poetry
- Node.js 22
- npm

