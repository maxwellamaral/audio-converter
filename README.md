[//]: # (summary-start)
Uma aplicação web moderna para converter arquivos de áudio M4A, OGG e vídeos MP4 para MP3, preservando os parâmetros originais do áudio (canais e frequência de amostragem). Desenvolvida com Python/FastAPI no backend e Vue.js no frontend, com suporte completo para Docker e CLI local.
[//]: # (summary-end)

# Audio Converter - M4A/MP4/OGG para MP3

Uma aplicação web moderna para converter arquivos de áudio M4A, OGG e vídeos MP4 para MP3, preservando os parâmetros originais do áudio (canais e frequência de amostragem). Desenvolvida com Python/FastAPI no backend e Vue.js no frontend, com suporte completo para Docker e interface de linha de comando (CLI) local.

## ✨ Características

- 🎵 **Conversão de Alta Qualidade**: Converte M4A, OGG e MP4 para MP3 preservando canais e frequência original
- 🎬 **Suporte a MP4**: Extrai e converte o áudio de arquivos de vídeo MP4
- 📊 **Progresso em Tempo Real**: Acompanhe a conversão com WebSocket e barra de progresso
- ⏱️ **Estimativa de Tempo**: Visualize tempo decorrido e tempo restante estimado
- 📝 **Logs Detalhados**: Veja exatamente o que está acontecendo durante a conversão
- 🌓 **Tema Dark/Light**: Alterne entre modos claro e escuro
- 🐳 **Docker Ready**: Execute facilmente com Docker Compose
- 💻 **CLI Local**: Interface de linha de comando para conversão sem container, com barra de progresso
- ✅ **Testes Automatizados**: Cobertura completa com pytest

## 🛠️ Tecnologias

### Backend

- **Python 3.11+**
- **FastAPI**: Framework web moderno e rápido
- **FFmpeg**: Processamento de áudio
- **WebSockets**: Comunicação em tempo real
- **uv**: Gerenciador de pacotes Python
- **pytest**: Framework de testes

### Frontend

- **Vue.js 3**: Framework JavaScript progressivo
- **Vite**: Build tool rápido
- **Axios**: Cliente HTTP
- **CSS Moderno**: Design responsivo com temas

## 📋 Pré-requisitos

### Opção 1: Docker (Recomendado)

- Docker
- Docker Compose

### Opção 2: Desenvolvimento Local

- Python 3.11+
- Node.js 20+
- FFmpeg
- uv (gerenciador de pacotes Python)

## 🚀 Instalação e Execução

### Com Docker (Recomendado)

```bash
# Clone o repositório
git clone https://github.com/maxwellamaral/audio-converter.git
cd audio-converter

# Inicie os containers
docker-compose up -d

# Acesse a aplicação
# Frontend: http://localhost:8010
# Documentação API: http://localhost:8010/api/docs
```

> O backend não fica exposto externamente — o nginx faz o proxy de `/api/` e `/ws/` para o serviço interno.

### Desenvolvimento Local

#### Backend

```bash
# Navegue até o diretório do projeto
cd audio-converter

# Instale as dependências com uv
uv sync --extra dev

# Inicie o servidor
uv run uvicorn src.backend.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
# Navegue até o diretório do frontend
cd src/frontend

# Instale as dependências
npm install

# Inicie o servidor de desenvolvimento
npm run dev

# Acesse em http://localhost:5173
```

## 🧪 Testes

### Backend (pytest)

```bash
# Execute todos os testes
uv run pytest

# Com cobertura
uv run pytest --cov=src/backend --cov-report=html

# Testes específicos
uv run pytest src/backend/tests/test_converter.py -v
```

### Visualizar relatório de cobertura

```bash
# Abra o relatório HTML
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

## 📖 Uso

### Interface Web

1. **Upload**: Arraste e solte um arquivo M4A, MP4 ou OGG, ou clique para selecionar
2. **Enviar**: Clique em "Enviar Arquivo" para fazer upload
3. **Converter**: Clique em "Iniciar Conversão"
4. **Acompanhar**: Veja o progresso em tempo real com logs detalhados
5. **Download**: Quando concluído, clique em "Baixar MP3"

### CLI Local

Converta arquivos diretamente no terminal, sem necessidade de container:

```bash
# Arquivo único
uv run convert arquivo.m4a
uv run convert video.mp4 -o saida.mp3

# Escolher bitrate (padrão: 192k)
uv run convert arquivo.m4a --bitrate 320k

# Pasta inteira
uv run convert pasta/

# Pasta com subpastas
uv run convert pasta/ --recursive

# Sobrescrever arquivos existentes
uv run convert pasta/ --recursive --overwrite
```

Opções disponíveis:

| Opção | Atalho | Descrição |
|-------|--------|-----------|
| `--output` | `-o` | Arquivo de saída (apenas para arquivo único) |
| `--bitrate` | `-b` | Bitrate do MP3 (ex: `128k`, `192k`, `320k`). Padrão: `192k` |
| `--recursive` | `-r` | Processar subpastas recursivamente |
| `--overwrite` | — | Sobrescrever arquivos de saída existentes |

## 🔌 API Endpoints

### REST API

- `GET /api/` - Health check
- `GET /api/health` - Status detalhado do sistema
- `POST /api/upload` - Upload de arquivo M4A, MP4 ou OGG
- `POST /api/convert/{file_id}` - Iniciar conversão
- `GET /api/download/{file_id}` - Download do arquivo convertido
- `DELETE /api/cleanup/{file_id}` - Limpar arquivos temporários

### WebSocket

- `WS /ws/{client_id}` - Conexão para atualizações em tempo real

Documentação interativa disponível em: `http://localhost:8010/api/docs`

## 📁 Estrutura do Projeto

```
audio-converter/
├── src/
│   ├── __init__.py
│   ├── cli.py                   # CLI local (uv run convert)
│   ├── backend/
│   │   ├── __init__.py
│   │   ├── main.py              # Aplicação FastAPI
│   │   ├── routes.py            # Endpoints da API
│   │   ├── converter.py         # Lógica de conversão (M4A/MP4/OGG)
│   │   ├── websocket_manager.py # Gerenciamento WebSocket
│   │   ├── models.py            # Modelos Pydantic
│   │   └── tests/               # Testes pytest
│   │       ├── conftest.py
│   │       ├── test_converter.py
│   │       ├── test_routes.py
│   │       └── test_websocket.py
│   └── frontend/
│       ├── src/
│       │   ├── App.vue          # Componente principal
│       │   ├── main.js          # Entry point
│       │   ├── components/      # Componentes Vue
│       │   │   ├── FileUploader.vue
│       │   │   ├── ConversionProgress.vue
│       │   │   └── ThemeToggle.vue
│       │   ├── services/        # Serviços API
│       │   │   ├── api.js
│       │   │   └── websocket.js
│       │   └── styles/
│       │       └── main.css     # Estilos globais
│       ├── index.html
│       ├── vite.config.js
│       └── package.json
├── Dockerfile.backend           # Dockerfile do backend
├── Dockerfile.frontend          # Dockerfile do frontend
├── docker-compose.yml           # Orquestração Docker
├── nginx.conf                   # Configuração Nginx
├── pyproject.toml               # Configuração Python/uv
├── .gitignore
├── README.md
└── AI_AGENT_INSTRUCTIONS.md     # Instruções para agentes IA
```

## 🎨 Temas

A aplicação suporta temas claro e escuro:

- Alterne usando o botão no canto superior direito
- A preferência é salva no localStorage
- Detecta automaticamente a preferência do sistema

## 🐛 Solução de Problemas

### FFmpeg não encontrado

```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Baixe de https://ffmpeg.org/download.html
```

### Porta já em uso

```bash
# Altere a porta no docker-compose.yml (serviço frontend)
ports:
  - "8080:80"    # Frontend (padrão: 8010)
```

### Problemas com WebSocket

- Verifique se o backend está rodando
- Confirme que não há firewall bloqueando a porta 8000
- Verifique os logs do navegador (F12 > Console)

## 📝 Licença

Este projeto é de código aberto e está disponível sob a licença MIT.

## 👥 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 🙏 Agradecimentos

- FastAPI pela excelente framework
- Vue.js pela reatividade incrível
- FFmpeg pelo poderoso processamento de áudio
- Comunidade open source

---

Desenvolvido com ❤️ usando Vue.js e Python
