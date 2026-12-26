# 💸 Price Monitor Dashboard

Dashboard de monitoramento e análise de preços desenvolvido em Python com Streamlit. Permite visualizar o histórico de preços, comparar ofertas entre lojas, identificar quedas de preço e gerenciar URLs de produtos.

O dashboard funciona de forma independente do coletor, consumindo os dados gerados pelo projeto [datacollector-go](https://github.com/Sc4rlxrd/datacollector-go).

## 🎯 Objetivo

O projeto tem como objetivo fornecer uma interface para acompanhar a evolução dos preços de produtos em diferentes lojas, facilitando a identificação de boas oportunidades de compra.

A aplicação é responsável exclusivamente pela visualização e pelo gerenciamento das URLs. A coleta dos preços é responsabilidade do coletor Go.

## 🏗️ Arquitetura

O Price Monitor é dividido em três repositórios independentes:

| Repositório | Responsabilidade |
|---|---|
| [datacollector-go](https://github.com/Sc4rlxrd/datacollector-go) | Coleta de preços, persistência SQLite e geração do JSON. |
| [price-monitor-dashboard](https://github.com/Sc4rlxrd/price-monitor-dashboard) | Interface web, visualização e gerenciamento de URLs. |
| [Price-Monitor-Oracle-Infra](https://github.com/Sc4rlxrd/Price-Monitor-Oracle-Infra) | Infraestrutura OCI, Docker Compose e integração dos serviços. |

### Integração entre os serviços

A comunicação entre o coletor e o dashboard acontece por meio de arquivos compartilhados, sem dependência direta entre as linguagens ou estruturas internas dos projetos.

- `precos.json`: gerado pelo coletor Go e consumido pelo dashboard Python.
- `urls.txt`: atualizado pelo dashboard e utilizado pelo coletor Go.

```text
                    Docker Compose
                          |
             +------------+------------+
             |                         |
       Collector Go              Dashboard Python
             |                         |
             |                         |
       Lê urls.txt              Atualiza urls.txt
       Gera precos.json          Lê precos.json
             |                         |
             +------------+------------+
                          |
                   Volumes compartilhados
```

### Estrutura dos volumes

A infraestrutura disponibiliza dois diretórios compartilhados:

```text
data/
└── precos.json

config/
└── urls.txt
```

As permissões são separadas conforme a responsabilidade de cada serviço:

| Arquivo | Collector Go | Dashboard Python |
|---|---|---|
| `data/precos.json` | Leitura e escrita | Somente leitura |
| `config/urls.txt` | Somente leitura | Leitura e escrita |

Dessa forma, o dashboard não precisa conhecer a implementação do coletor, apenas o formato dos dados disponibilizados.

## ✨ Funcionalidades

- **Filtros dinâmicos:** seleção de lojas, produtos e períodos.
- **Melhor oferta atual:** identifica o menor preço mais recente por produto entre as lojas selecionadas.
- **Histórico de preços:** visualização da evolução dos preços ao longo do tempo.
- **Comparativo de preços:** comparação entre lojas na última coleta.
- **Alertas visuais de queda:** identificação de produtos com redução de preço.
- **Histórico completo:** tabela com os registros de coleta.
- **Exportação CSV:** download dos dados filtrados.
- **Gerenciamento de URLs:** cadastro de novos produtos pela interface do dashboard.

## 🛠️ Tecnologias utilizadas

- Python 3.13
- Streamlit
- Pandas
- Plotly
- Docker

## 📂 Estrutura do projeto

```text
price-monitor-dashboard/
├── components/
│   ├── __init__.py
│   ├── history_chart.py
│   ├── latest_comparison_chart.py
│   ├── price_drop_cards.py
│   └── url_form.py
├── services/
│   ├── __init__.py
│   └── url_manager.py
├── dashboard.py
├── Dockerfile
├── requirements.txt
└── README.md
```

## 📊 Contrato de dados

O dashboard consome o arquivo `precos.json` produzido pelo coletor Go.

O JSON deve conter os seguintes campos:

| Campo | Descrição |
|---|---|
| `collectionDate` | Data e horário da coleta. |
| `model` | Nome ou identificação do produto. |
| `price` | Preço encontrado. |
| `store` | Loja responsável pela oferta. |

Exemplo:

```json
[
  {
    "collectionDate": "2026-12-26T10:00:00-03:00",
    "model": "Produto exemplo",
    "price": 1999.90,
    "store": "KaBuM"
  }
]
```

O dashboard valida a presença dessas colunas antes de carregar os dados.

## 🚀 Execução local

### Pré-requisitos

- Python 3.13 ou superior.
- Git.
- Arquivo `precos.json` gerado pelo coletor ou um JSON de teste compatível.

### 1. Clonar o repositório

```bash
git clone https://github.com/Sc4rlxrd/price-monitor-dashboard.git

cd price-monitor-dashboard
```

### 2. Criar ambiente virtual

```bash
python -m venv .venv
```

Ativar:

```bash
source .venv/bin/activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar os arquivos

O dashboard utiliza variáveis de ambiente para localizar os arquivos de dados e configuração.

```bash
export PRICE_DATA_FILE="/caminho/para/data/precos.json"
export URLS_FILE="/caminho/para/config/urls.txt"
```

Esses caminhos devem apontar para arquivos existentes ou acessíveis ao usuário que executa a aplicação.

### 5. Executar o dashboard

```bash
streamlit run dashboard.py
```

A aplicação ficará disponível em:

```text
http://localhost:8501
```

## 🐳 Docker

O projeto possui um Dockerfile próprio para construir a imagem do dashboard.

### Construir a imagem

```bash
docker build -t price-monitor-dashboard .
```

### Executar o container

Considerando que os diretórios compartilhados estejam disponíveis localmente:

```bash
mkdir -p data config
touch data/precos.json config/urls.txt
```

Executar:

```bash
docker run -d \
  --name price-monitor-dashboard \
  -p 8501:8501 \
  -e PRICE_DATA_FILE=/data/precos.json \
  -e URLS_FILE=/config/urls.txt \
  -v "$PWD/data:/data:ro" \
  -v "$PWD/config:/config:rw" \
  price-monitor-dashboard
```

A aplicação ficará disponível em:

```text
http://localhost:8501
```

**Observação:** o arquivo `precos.json` precisa conter dados válidos para que o dashboard apresente os gráficos e indicadores. O comando `touch` apenas cria o arquivo vazio e não gera dados.

## ⚙️ Variáveis de ambiente

| Variável | Descrição | Padrão |
|---|---|---|
| `PRICE_DATA_FILE` | Caminho do JSON de preços. | `data/precos.json` dentro do projeto. |
| `URLS_FILE` | Caminho do arquivo de URLs. | `urls.txt` na raiz do projeto. |

Os valores padrão são destinados à execução local. Em ambientes Docker, recomenda-se configurar explicitamente as duas variáveis.

## 🔗 Integração com o Collector Go

Na infraestrutura de produção, os dois containers utilizam os mesmos diretórios compartilhados.

### Collector Go

```yaml
environment:
  COLLECTOR_OUTPUT_FILE: /data/precos.json
  COLLECTOR_URLS_FILE: /config/urls.txt

volumes:
  - ./data:/data:rw
  - ./config:/config:ro
```

### Dashboard Python

```yaml
environment:
  PRICE_DATA_FILE: /data/precos.json
  URLS_FILE: /config/urls.txt

volumes:
  - ./data:/data:ro
  - ./config:/config:rw
```

Essa configuração garante que:

1. O dashboard consiga cadastrar e atualizar URLs.
2. O coletor consiga ler as URLs cadastradas.
3. O coletor consiga gerar e atualizar o arquivo de preços.
4. O dashboard consiga consumir os dados sem permissão para modificá-los.

A orquestração dos serviços e a configuração dos volumes ficam sob responsabilidade do repositório de infraestrutura.

## 📦 Publicação da imagem

A imagem Docker do dashboard será publicada no GitHub Container Registry (GHCR).

Repositório da imagem:

```text
ghcr.io/sc4rlxrd/price-monitor-dashboard
```

O pipeline CI/CD deste repositório será responsável por:

- Validar o código Python.
- Construir a imagem Docker.
- Publicar a imagem no GHCR.
- Gerenciar tags de versão e identificação do commit.

A infraestrutura poderá consumir a imagem publicada sem precisar construir o dashboard durante o deploy.

## 🔒 Considerações de segurança

- O dashboard utiliza acesso somente de leitura ao diretório de dados.
- O dashboard possui acesso de leitura e escrita ao diretório de configuração.
- O coletor Go possui acesso de leitura e escrita aos dados e somente leitura à configuração.
- A aplicação não armazena credenciais de lojas.
- A exposição pública da aplicação deve ser controlada pela infraestrutura, preferencialmente com HTTPS e autenticação.

## ⚠️ Limitações

- A atualização dos dados depende da execução do coletor Go.
- O dashboard não realiza scraping diretamente.
- A atualização dos dados em tela utiliza cache do Streamlit, com TTL de 300 segundos.
- O formato do JSON precisa permanecer compatível com o contrato de dados definido pelo dashboard.
- As lojas disponíveis no gerenciamento de URLs precisam estar alinhadas com as lojas suportadas pela aplicação.

## 👨‍💻 Autor

Desenvolvido por [Sc4rlxrd](https://github.com/Sc4rlxrd).

Projeto pessoal de estudos envolvendo Python, Go, Docker, CI/CD e infraestrutura como código com Terraform e Oracle Cloud Infrastructure.
