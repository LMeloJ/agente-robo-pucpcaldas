# Quick Start Guide

## Backend Setup (5 minutes)

1. **Install uv** (if not already installed):
   ```bash
   # Windows
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # Mac/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Navigate to backend directory**:
   ```bash
   cd robo/backend
   ```

3. **Create `.env` file**:
   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   OPENAI_API_KEY=your_openai_api_key_for_trace
   ```
   
   Get your Google API key from: https://makersuite.google.com/app/apikey
   Get your OpenAI API key from: https://platform.openai.com/api-keys

4. **Install dependencies**:
   ```bash
   uv sync
   ```

5. **Run the server**:
   ```bash
   uv run python app.py
   ```
   
   Or with auto-reload:
   ```bash
   uv run uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Test the API**:
   - Open browser: http://localhost:8000/docs
   - Try the `/chat` endpoint with:
     ```json
     {
       "prompt": "What is the sky?",
       "session_id": "test"
     }
     ```

## Android App Setup

1. **Open Android Studio**

2. **Open the project**:
   - File → Open → Select `robo/android` folder

3. **Update API URL** (if needed):
   - Open `app/src/main/java/com/robo/chat/ChatApiService.kt`
   - For emulator: Keep `http://10.0.2.2:8000/`
   - For physical device: Change to your computer's IP (e.g., `http://192.168.1.100:8000/`)
   - Find your IP: 
     - Windows: `ipconfig` → IPv4 Address
     - Mac/Linux: `ifconfig` or `ip addr`

4. **Build and Run**:
   - Connect device/emulator
   - Click Run button (▶️)
   - Grant microphone permission when prompted

5. **Test**:
   - Tap "Start Recording"
   - Ask a question like "What is the sky?"
   - Wait for response
   - Check genie wishes counter (should decrease from 3)

## Troubleshooting

### Backend won't start
- Check `.env` file exists and has valid keys
- Make sure port 8000 is free: `netstat -an | findstr 8000` (Windows) or `lsof -i :8000` (Mac/Linux)

### Android can't connect
- **Emulator**: Use `http://10.0.2.2:8000/`
- **Physical device**: 
  - Ensure phone and computer on same WiFi
  - Use computer's local IP (not localhost)
  - Check firewall allows port 8000
  - Try disabling Windows Firewall temporarily to test

### No audio/TTS
- Check device volume
- Verify TTS language is installed in Android settings
- Check microphone permission is granted

### API errors
- Verify Google API key is valid
- Check API quotas/limits
- View trace at: https://platform.openai.com/traces

