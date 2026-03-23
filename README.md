[//]: # (summary-start)
Uma aplicação web moderna para converter arquivos de áudio M4A para MP3, preservando os parâmetros originais do áudio (canais e frequência de amostragem). Desenvolvida com Python/FastAPI no backend e Vue.js no frontend, com suporte completo para Docker.
[//]: # (summary-end)

# Audio Converter - M4A para MP3

Uma aplicação web moderna para converter arquivos de áudio M4A para MP3, preservando os parâmetros originais do áudio (canais e frequência de amostragem). Desenvolvida com Python/FastAPI no backend e Vue.js no frontend, com suporte completo para Docker.

## ✨ Características

- 🎵 **Conversão de Alta Qualidade**: Converte M4A para MP3 preservando canais e frequência original
- 📊 **Progresso em Tempo Real**: Acompanhe a conversão com WebSocket e barra de progresso
- ⏱️ **Estimativa de Tempo**: Visualize tempo decorrido e tempo restante estimado
- 📝 **Logs Detalhados**: Veja exatamente o que está acontecendo durante a conversão
- 🌓 **Tema Dark/Light**: Alterne entre modos claro e escuro
- 🐳 **Docker Ready**: Execute facilmente com Docker Compose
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
git clone <repository-url>
cd 02-audio-converter

# Inicie os containers
docker-compose up -d

# Acesse a aplicação
# Frontend: http://localhost
# Backend API: http://localhost:8000
# Documentação API: http://localhost:8000/docs
```

### Desenvolvimento Local

#### Backend

```bash
# Navegue até o diretório do projeto
cd 02-audio-converter

# Instale as dependências com uv
uv pip install -e ".[dev]"

# Inicie o servidor
uvicorn src.backend.main:app --reload --host 0.0.0.0 --port 8000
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

1. **Upload**: Arraste e solte um arquivo M4A ou clique para selecionar
2. **Enviar**: Clique em "Enviar Arquivo" para fazer upload
3. **Converter**: Clique em "Iniciar Conversão"
4. **Acompanhar**: Veja o progresso em tempo real com logs detalhados
5. **Download**: Quando concluído, clique em "Baixar MP3"

## 🔌 API Endpoints

### REST API

- `GET /` - Health check
- `GET /health` - Status detalhado do sistema
- `POST /upload` - Upload de arquivo M4A
- `POST /convert/{file_id}` - Iniciar conversão
- `GET /download/{file_id}` - Download do arquivo convertido
- `DELETE /cleanup/{file_id}` - Limpar arquivos temporários

### WebSocket

- `WS /ws/{client_id}` - Conexão para atualizações em tempo real

Documentação interativa disponível em: `http://localhost:8000/docs`

## 📁 Estrutura do Projeto

```
02-audio-converter/
├── src/
│   ├── backend/
│   │   ├── __init__.py
│   │   ├── main.py              # Aplicação FastAPI
│   │   ├── routes.py            # Endpoints da API
│   │   ├── converter.py         # Lógica de conversão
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
# Altere as portas no docker-compose.yml
ports:
  - "8001:8000"  # Backend
  - "8080:80"    # Frontend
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
