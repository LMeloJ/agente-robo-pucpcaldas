# Projeto Robô Chat

Solução completa para um robô Android que interage com a API do Gemini para responder perguntas de jovens ingressantes na universidade.

## Estrutura do Projeto

```
robo/
├── backend/          # Backend Python FastAPI com integração Gemini
└── android/          # App Android para interação por voz
```

## Como Rodar

### Backend

1. Entre na pasta do backend:
```bash
cd backend
```

2. Crie um arquivo `.env` com suas chaves de API:
```env
GOOGLE_API_KEY=sua_chave_google_aqui
OPENAI_API_KEY=sua_chave_openai_aqui
```

3. Instale as dependências:
```bash
uv sync
```

4. Execute o servidor:
```bash
uv run python app.py
```

O servidor estará disponível em `http://localhost:8000`

### App Android

1. Abra a pasta `android` no Android Studio

2. Configure a URL da API em `app/src/main/java/com/robo/chat/ChatApiService.kt`:
   - Para emulador: `http://10.0.2.2:8000/` (padrão)
   - Para dispositivo físico: use o IP do seu computador (ex: `http://192.168.1.100:8000/`)

3. Compile e execute o app

## Funcionalidades

- 🎤 Gravação de voz
- 🗣️ Conversão de voz para texto
- 🤖 Chat com IA (Gemini)
- 🔊 Conversão de texto para voz
- ✨ Interface mostra perguntas restantes (janela de 3 perguntas)

## Como Funciona

1. Usuário grava voz → App converte para texto
2. App envia pergunta → Backend processa com Gemini
3. Resposta recebida → App converte para áudio e reproduz
4. Contexto mantido → Backend guarda histórico de 3 perguntas, depois reseta

## Recursos de Segurança

O robô está configurado para:
- Usar linguagem simples e amigável
- Nunca usar palavrões
- Recusar perguntas inadequadas
- Manter respostas curtas (2-3 frases)

## Solução de Problemas

**Backend:**
- Verifique se o arquivo `.env` existe com chaves válidas
- Confirme que a porta 8000 não está em uso

**Android:**
- Garanta que a permissão de microfone foi concedida
- Verifique a conectividade de rede
- Para dispositivos físicos, certifique-se de que estão na mesma rede

## Licença

MIT

