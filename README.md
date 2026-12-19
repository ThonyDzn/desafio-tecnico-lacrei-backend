# Lacrei Saúde — API Back-end

API RESTful para o gerenciamento de profissionais de saúde e consultas médicas. O projeto foi desenvolvido com Python 3.13, Django 6.1 e Django REST Framework, com foco em organização, segurança e integridade dos dados.

---

## Funcionalidades

A API disponibiliza os seguintes recursos:

- **Profissionais de saúde:** operações completas de criação, listagem, consulta por ID, atualização e exclusão.
- **Consultas médicas:** operações completas de criação, listagem, consulta, atualização e exclusão.
- **Busca de consultas por profissional:** permite filtrar as consultas usando o ID da pessoa profissional, informado como parâmetro da URL.
- **Autenticação:** utiliza Token Authentication do Django REST Framework.
- **Controle de permissões:** somente usuários administradores podem excluir profissionais de saúde.
- **Integridade dos relacionamentos:** a chave estrangeira utiliza `PROTECT`, impedindo a exclusão de um profissional que possua consultas vinculadas.
- **Documentação da API:** disponibiliza Swagger UI e Redoc nos caminhos `/api/v1/swagger/` e `/api/v1/redoc/`.

---

## Tecnologias utilizadas

A tabela apresenta as principais tecnologias e versões utilizadas no projeto.

| Categoria | Tecnologia | Versão |
|-----------|------------|--------|
| Linguagem | Python | 3.13 |
| Framework | Django | 6.1.x |
| API | Django REST Framework | 3.18.x |
| Banco de dados | PostgreSQL | 16 |
| Gerenciamento de dependências | Poetry | 2.x |
| Análise estática e lint | Ruff | Latest |
| Testes | Django Test + Coverage | Latest |
| Containerização | Docker | Latest |
| CI/CD | GitHub Actions | Latest |

---

## Estrutura do projeto

O código está organizado em aplicações Django, com responsabilidades separadas para os recursos da API e os componentes compartilhados.

```text
lacrei/
├── .github/workflows/ci.yml      # Pipeline de CI/CD
├── apps/
│   ├── api/urls.py               # Roteamento da API v1
│   ├── core/                     # Componentes compartilhados: permissões, exceções e testes
│   ├── profissionais/            # Aplicação de profissionais de saúde
│   └── consultas/                # Aplicação de consultas médicas
├── config/                       # Configurações do Django
├── .env.example                  # Modelo das variáveis de ambiente
├── Dockerfile                    # Build multi-stage da imagem Docker
├── docker-compose.yml            # Ambiente local: backend e PostgreSQL
└── pyproject.toml                # Dependências e configuração das ferramentas
```

---

## Configuração e execução local

### Pré-requisitos

Antes de iniciar, verifique se as seguintes ferramentas estão instaladas:

- Python 3.13 ou superior;
- Poetry 2.x;
- PostgreSQL 16 ou superior.

### Instalação

Siga os passos abaixo para preparar o ambiente e iniciar a aplicação.

```bash
# Clone o repositório
git clone <repository-url>
cd lacrei

# Instale as dependências do projeto
poetry install

# Crie o arquivo de variáveis de ambiente
cp .env.example .env

# Edite o arquivo .env com as credenciais e configurações do PostgreSQL

# Aplique as migrações do banco de dados
poetry run python manage.py migrate

# Crie um usuário administrador
poetry run python manage.py createsuperuser

# Gere um token de acesso à API para o usuário informado
poetry run python manage.py drf_create_token <username>

# Inicie o servidor de desenvolvimento
poetry run python manage.py runserver
```

Após a inicialização, a API estará disponível em:

`http://localhost:8000/api/v1/`

### Variáveis de ambiente

Configure as variáveis no arquivo `.env`. A tabela abaixo apresenta a finalidade de cada uma e informa se seu preenchimento é obrigatório.

| Variável | Descrição | Obrigatória |
|----------|-----------|-------------|
| `DJANGO_SECRET_KEY` | Chave secreta utilizada pelo Django | Sim, em produção |
| `DJANGO_DEBUG` | Ativa ou desativa o modo de depuração | Não |
| `DJANGO_ALLOWED_HOSTS` | Lista de hosts permitidos, separados por vírgula (CSV) | Não |
| `POSTGRES_DB` | Nome do banco de dados | Sim |
| `POSTGRES_USER` | Usuário do banco de dados | Sim |
| `POSTGRES_PASSWORD` | Senha do banco de dados | Sim |
| `POSTGRES_HOST` | Host do banco de dados | Sim |
| `POSTGRES_PORT` | Porta do banco de dados | Sim |
| `CORS_ALLOWED_ORIGINS` | Lista de origens autorizadas pelo CORS, separadas por vírgula (CSV) | Não |

Não versione o arquivo `.env` nem armazene credenciais diretamente no código. O repositório deve conter apenas o arquivo `.env.example` como modelo de configuração.

---

## Execução com Docker

Para executar a aplicação em containers, é necessário ter o Docker Desktop ou o Docker Engine instalado.

### Comandos disponíveis

```bash
# Construir as imagens e iniciar os serviços
docker compose up --build

# Construir as imagens e iniciar os serviços em segundo plano
docker compose up -d --build

# Acompanhar os logs do backend
 docker compose logs -f backend

# Aplicar as migrações do banco de dados
docker compose exec backend python manage.py migrate

# Criar um usuário administrador
docker compose exec backend python manage.py createsuperuser

# Gerar um token de acesso à API
docker compose exec backend python manage.py drf_create_token <username>

# Parar os serviços
docker compose down

# Parar os serviços e remover os volumes, incluindo os dados persistidos do banco
docker compose down -v
```

### Serviços disponíveis

Com o ambiente iniciado, os serviços estarão acessíveis nos seguintes endereços:

- **Backend:** `http://localhost:8000`
- **PostgreSQL:** `localhost:5432`

> **Atenção:** o comando `docker compose down -v` remove os volumes associados ao ambiente e, consequentemente, os dados persistidos do banco de dados.

---

## Endpoints da API

### URL base

Todos os endpoints descritos nesta seção utilizam a seguinte URL base:

```text
http://localhost:8000/api/v1/
```

### Profissionais de saúde

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/profissionais/` | Lista os profissionais cadastrados |
| POST | `/profissionais/` | Cadastra um novo profissional |
| GET | `/profissionais/{id}/` | Consulta um profissional pelo ID |
| PUT | `/profissionais/{id}/` | Atualiza todos os dados do profissional |
| PATCH | `/profissionais/{id}/` | Atualiza parcialmente os dados do profissional |
| DELETE | `/profissionais/{id}/` | Exclui um profissional (somente administradores) |

### Consultas médicas

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/consultas/` | Lista as consultas cadastradas |
| POST | `/consultas/` | Cadastra uma nova consulta |
| GET | `/consultas/{id}/` | Consulta uma consulta pelo ID |
| PUT | `/consultas/{id}/` | Atualiza todos os dados da consulta |
| PATCH | `/consultas/{id}/` | Atualiza parcialmente os dados da consulta |
| DELETE | `/consultas/{id}/` | Exclui uma consulta |

### Filtrar consultas por profissional

Para retornar somente as consultas vinculadas a uma pessoa profissional específica, informe seu UUID no parâmetro `profissional_id`:

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/consultas/?profissional_id={uuid}` | Lista as consultas vinculadas ao profissional informado |

### Autenticação

Todas as rotas exigem autenticação por token. Inclua o token no cabeçalho `Authorization` de cada requisição:

```http
Authorization: Token <seu-token>
```

### Permissões

As permissões variam conforme o tipo de operação e o perfil do usuário autenticado.

| Operação | Usuário autenticado | Administrador (`is_staff`) |
|----------|---------------------|----------------------------|
| Listar ou consultar profissionais | ✅ | ✅ |
| Criar ou atualizar profissionais | ✅ | ✅ |
| **Excluir profissionais** | ❌ | ✅ |
| Listar ou consultar consultas | ✅ | ✅ |
| Criar, atualizar ou excluir consultas | ✅ | ✅ |

---

## Testes automatizados

Os testes podem ser executados com o Django Test. Para medir a cobertura, o projeto utiliza Coverage.

### Executar todos os testes

```bash
poetry run python manage.py test apps.profissionais.tests apps.consultas.tests apps.core.tests
```

### Executar os testes com medição de cobertura

```bash
poetry run coverage run --rcfile=.coveragerc manage.py test \
  apps.profissionais.tests \
  apps.consultas.tests \
  apps.core.tests
```

### Exibir o relatório de cobertura no terminal

```bash
poetry run coverage report --rcfile=.coveragerc
```

### Gerar o relatório HTML

```bash
poetry run coverage html --rcfile=.coveragerc
```

Depois de gerar o relatório, abra `htmlcov/index.html` no navegador para consultar os detalhes da cobertura.

### Resultados atuais

- **Cobertura mínima exigida:** 70%, verificada automaticamente no CI.
- **Cobertura atual:** aproximadamente 77%.
- **Total de testes:** 49.

---

## Qualidade e padronização do código

O Ruff é utilizado para analisar e manter a qualidade e a consistência do código Python.

### Verificar problemas

```bash
poetry run ruff check .
```

### Corrigir automaticamente os problemas compatíveis

```bash
poetry run ruff check . --fix
```

### Formatar o código

```bash
poetry run ruff format .
```

A configuração do Ruff está definida em `pyproject.toml` e inclui:

- **Versão-alvo:** Python 3.13.
- **Regra ignorada:** `RUF012`, relacionada a atributos de classe do Django, como `Meta` e ViewSets.

---

## Pipeline de CI/CD

O pipeline de integração contínua está definido em `.github/workflows/ci.yml`.

### Eventos que acionam o pipeline

O workflow é executado em eventos de `push` e `pull_request` direcionados às branches `main` ou `master`.

### Etapas do pipeline

1. **Lint:** executa as verificações do Ruff.
2. **Testes:** executa a suíte de testes utilizando PostgreSQL e verifica se a cobertura é igual ou superior a 70%.
3. **Build Docker:** constrói a imagem com Docker multi-stage e verifica sua inicialização.
4. **Summary:** reúne e apresenta os resultados das etapas anteriores.

### Secrets necessários

Configure o seguinte secret no GitHub Actions:

- `DJANGO_SECRET_KEY` — chave secreta utilizada pelo Django em produção.

---

## Estratégia de rollback

O rollback permite restaurar uma versão anterior da aplicação caso uma atualização apresente problemas.

### Restaurar uma versão usando imagens Docker versionadas

As imagens Docker podem ser identificadas por tags de versão. Dessa forma, é possível selecionar uma versão específica para o deploy.

```bash
# Criar uma tag para identificar a versão
 docker tag lacrei-backend:latest lacrei-backend:v1.2.3

# Baixar a imagem da versão específica e atualizar os serviços
docker compose pull lacrei-backend:v1.2.3
docker compose up -d
```

### Recuperação do banco de dados

A estratégia de recuperação depende do tipo de falha:

| Cenário | Estratégia |
|---------|------------|
| Falha durante uma migração | Executar `docker compose exec backend python manage.py migrate <app> <migração_anterior>` para retornar à migração anterior da aplicação indicada |
| Corrupção de dados | Restaurar os dados usando `pg_dump` ou um backup do volume |
| Erro na aplicação | Realizar o deploy de uma imagem Docker da versão anterior |

### Cuidados durante o rollback

- As migrações do Django são reversíveis por padrão, desde que a operação e a migração tenham sido implementadas de forma reversível.
- A restrição `PROTECT` na chave estrangeira ajuda a evitar perdas acidentais de dados relacionados.
- As migrações devem ser testadas em staging antes de serem aplicadas em produção.
- Faça um backup antes de executar migrações de maior impacto.

---

## Decisões técnicas

As principais decisões de implementação e suas justificativas estão registradas abaixo.

| Decisão | Justificativa |
|---------|---------------|
| **UUID como chave primária** | Facilita a identificação distribuída, evita enumeração sequencial de registros e é compatível com processos de merge. |
| **PostgreSQL** | Banco de dados adequado para produção e utilizado em todos os ambientes do projeto. |
| **Token Authentication em vez de JWT** | Solução mais simples, integrada ao Django REST Framework e com possibilidade de revogação dos tokens. |
| **`IsAdminOrAuthenticatedWrite`** | Implementa a regra de negócio segundo a qual somente administradores podem excluir profissionais. |
| **`PROTECT` na chave estrangeira** | Impede a existência de consultas órfãs e preserva a integridade dos dados. |
| **ViewSets e Routers** | Mantêm a API alinhada ao padrão REST e reduzem código repetitivo. |
| **Ruff** | Reúne ferramentas rápidas de análise e formatação, com suporte às versões modernas do Python. |
| **Docker multi-stage** | Reduz o tamanho da imagem final (aproximadamente 150 MB, em comparação com 500 MB). |
| **Usuário sem privilégios de root** | Segue uma boa prática de segurança na execução dos containers. |
| **Logging JSON estruturado** | Facilita a integração com ferramentas como ELK, Grafana e Loki. |

---

## Uso de inteligência artificial

A inteligência artificial foi utilizada exclusivamente como **ferramenta de apoio** durante o desenvolvimento, nas seguintes atividades:

- **Geração de código inicial (boilerplate):** estrutura do Django e modelos iniciais de Models, Serializers e Views.
- **Planejamento de testes:** elaboração de cenários para operações CRUD, segurança e casos de borda (*edge cases*).
- **Documentação:** apoio na descrição dos contratos da API, das regras de negócio e dos diagramas.
- **Configuração do ambiente:** auxílio na configuração do Docker, CI/CD, Poetry, Ruff e Coverage.
- **Revisão de código:** apoio na identificação e correção de problemas de lint, na aplicação de boas práticas de segurança e no tratamento de erros.

**Todas as decisões arquiteturais, a definição da estrutura, os comandos e as escolhas técnicas foram realizados por uma pessoa desenvolvedora.**

---

## Referência rápida de comandos

Os comandos a seguir reúnem as operações mais utilizadas durante o desenvolvimento.

### Desenvolvimento local — requer PostgreSQL

```bash
poetry install
cp .env.example .env
# Edite .env com as configurações do PostgreSQL
poetry run python manage.py migrate
poetry run python manage.py runserver
```

### Testes e cobertura

```bash
poetry run python manage.py test apps.profissionais.tests apps.consultas.tests apps.core.tests
poetry run coverage run --rcfile=.coveragerc manage.py test apps.profissionais.tests apps.consultas.tests apps.core.tests
poetry run coverage report --rcfile=.coveragerc
```

### Análise e formatação com Ruff

```bash
poetry run ruff check .
poetry run ruff check . --fix
```

### Docker — requer Docker Desktop ou Docker Engine

```bash
docker compose up --build
docker compose down
```
