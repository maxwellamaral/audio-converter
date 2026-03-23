# Instruções para Executar a Aplicação - Modo Desenvolvimento

## ⚠️ Importante: Caminho WSL

Devido ao caminho WSL (`\\wsl.localhost\Ubuntu\...`), é recomendado executar os comandos diretamente no terminal WSL ou copiar o projeto para um diretório Windows local.

## Opção 1: Executar no WSL (Recomendado)

### 1. Abra um terminal WSL (Ubuntu)

```bash
# Navegue até o diretório do projeto
cd /mnt/wsl/dev_disk/01-personal/02-audio-converter

# Instale as dependências do backend
pip3 install fastapi uvicorn[standard] python-multipart websockets ffmpeg-python pydantic aiofiles

# Inicie o backend
python3 run_backend.py
```

### 2. Em outro terminal WSL, inicie o frontend

```bash
cd /mnt/wsl/dev_disk/01-personal/02-audio-converter/src/frontend

# Instale as dependências
npm install

# Inicie o servidor de desenvolvimento
npm run dev
```

## Opção 2: Copiar para Diretório Windows

### 1. Copie o projeto para um diretório local

```powershell
# No PowerShell
Copy-Item -Path "\\wsl.localhost\Ubuntu\mnt\wsl\dev_disk\01-personal\02-audio-converter" -Destination "C:\Projects\audio-converter" -Recurse
cd C:\Projects\audio-converter
```

### 2. Instale e execute o backend

```powershell
# Instale as dependências
pip install fastapi uvicorn[standard] python-multipart websockets ffmpeg-python pydantic aiofiles

# Execute o backend
python run_backend.py
```

### 3. Em outro terminal PowerShell, execute o frontend

```powershell
cd C:\Projects\audio-converter\src\frontend

# Instale as dependências
npm install

# Execute o servidor de desenvolvimento
npm run dev
```

## Opção 3: Usar Docker (Mais Simples)

```bash
# No diretório do projeto
docker-compose up -d --build

# Acesse:
# Frontend: http://localhost
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Verificar se está funcionando

### Backend (deve mostrar):

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
✅ FFmpeg is available
INFO:     Application startup complete.
```

### Frontend (deve mostrar):

```
VITE v6.x.x  ready in xxx ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
```

## Acessar a Aplicação

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Documentação API**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Testar a Aplicação

1. Abra http://localhost:5173 no navegador
2. Arraste um arquivo .m4a para a área de upload
3. Clique em "Enviar Arquivo"
4. Clique em "Iniciar Conversão"
5. Observe o progresso em tempo real
6. Quando concluído, clique em "Baixar MP3"

## Solução de Problemas

### FFmpeg não encontrado

```bash
# Ubuntu/WSL
sudo apt-get update
sudo apt-get install ffmpeg

# Windows (use Chocolatey)
choco install ffmpeg

# Ou baixe de: https://ffmpeg.org/download.html
```

### Porta já em uso

```bash
# Mude a porta do backend em run_backend.py (linha com port=8000)
# Mude a porta do frontend em vite.config.js (linha com port: 5173)
```

### Erro de módulo não encontrado

```bash
# Certifique-se de estar no diretório raiz do projeto
# Execute: python run_backend.py (não uvicorn diretamente)
```

## Logs e Debug

### Ver logs do backend

Os logs aparecem diretamente no terminal onde você executou `python run_backend.py`

### Ver logs do frontend

Os logs aparecem no terminal onde você executou `npm run dev`

### Ver logs do navegador

Pressione F12 no navegador e vá para a aba Console

---

**Nota**: Se você continuar tendo problemas com o caminho WSL, a opção mais simples é usar Docker com `docker-compose up -d --build`.
