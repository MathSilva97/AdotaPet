# AdotaPet

Sistema de gestão de resgates, adoções e doações desenvolvido para a Associação Patas do Amanhã, ONG fictícia de proteção animal.

## Sobre o projeto

O AdotaPet foi desenvolvido como parte do Projeto Integrador Extensionista I (PIE I) do curso de Análise e Desenvolvimento de Sistemas.

O objetivo é centralizar informações sobre animais resgatados, adoções, doações e estoque de materiais, auxiliando na organização das atividades de uma ONG de proteção animal.

A organização e os dados utilizados são fictícios, destinados exclusivamente à demonstração acadêmica.

## Funcionalidades

- Autenticação de usuários.
- Perfis de coordenador e voluntário.
- Cadastro, consulta e edição de animais.
- Cadastro de contatos.
- Registro e histórico de adoções.
- Registro de devoluções.
- Controle de doações.
- Cadastro de produtos.
- Controle de entradas e saídas de estoque.
- Alertas de estoque baixo.
- Painel de indicadores.
- Relatórios por período.
- Cadastro de usuários.

## Tecnologias utilizadas

- Python
- Flask
- SQLite
- HTML5
- CSS3
- JavaScript
- API REST
- OpenAPI 3.0.3
- Git e GitHub

## Estrutura do projeto

- backend/: aplicação Flask e API REST.
- frontend/: interface web do sistema.
- database/: script de criação do banco de dados.
- docs/: documentação acadêmica, diagramas e especificação da API.
- requirements.txt: dependências do projeto.
- .env.example: referência de variáveis de ambiente.
- .gitignore: arquivos excluídos do versionamento.

## Instalação e execução no Windows

É necessário possuir Python 3.10 ou superior instalado.

Abra o terminal na pasta principal do projeto e execute:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python backend/app.py
```

Após iniciar o servidor, acesse:

http://127.0.0.1:5000

## Acesso demonstrativo

- E-mail: admin@adotapet.test
- Senha: AdotaPet123!

O banco de dados é criado automaticamente.

As credenciais são destinadas exclusivamente ao ambiente local de demonstração. Não utilize dados pessoais reais.

## Demonstração do sistema

1. Acesse o sistema com o usuário demonstrativo.
2. Cadastre um animal disponível para adoção.
3. Cadastre um contato.
4. Registre uma adoção.
5. Cadastre um produto no estoque.
6. Registre uma doação de 20 kg de ração.
7. Registre uma saída de 5 kg.
8. Confira o saldo de 15 kg.
9. Consulte os indicadores e relatórios.

## Documentação

A pasta docs contém o Documento de Visão do projeto, os diagramas de modelagem e a documentação da API REST.

## Estado do projeto

O sistema foi executado localmente e suas principais funcionalidades foram demonstradas com dados fictícios.

Foram realizadas verificações manuais de cadastro de animais, contatos, adoções, doações, movimentações de estoque, indicadores, relatórios e cadastro de usuários.

Os testes completos de integração, segurança e validação com o professor permanecem pendentes.

## Segurança e limitações

O projeto possui finalidade acadêmica e não deve ser utilizado em produção sem revisão de segurança.

Antes de uma publicação em produção, será necessário configurar credenciais próprias, segredo de sessão, HTTPS, proteção contra CSRF e abuso, rotinas de backup e testes adicionais.

O arquivo .env.example serve como referência para a configuração das variáveis de ambiente.

O banco de dados local e informações confidenciais não devem ser publicados no repositório.

## Projeto acadêmico

Projeto Integrador Extensionista I (PIE I).

Curso: Análise e Desenvolvimento de Sistemas.

Projeto: AdotaPet.

Organização: Associação Patas do Amanhã (fictícia).

## Relatório final e continuidade

Autor: Matheus Eduardo da Silva — UNIMAR.

Repositório: https://github.com/MathSilva97/AdotaPet

O relatório consolidado está em `docs/AdotaPet_Documento_de_Visao.pdf`. A versão revisada foi submetida a 12 verificações manuais locais em 03/12/2026, descritas no apêndice. Validação acadêmica e com ONG real, testes completos e implantação permanecem pendentes.
