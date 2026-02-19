# Jarvis AI Agent Setup Guide

## Step 1: Claude Desktop Configuration

1. **Install Claude Desktop**: Download from [claude.ai](https://claude.ai/download)

2. **Configure MCP Servers**:
   - Copy the `claude_desktop_config.json` to your Claude Desktop config location:
     - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
     - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
     - **Linux**: `~/.config/claude/claude_desktop_config.json`

3. **Restart Claude Desktop** after adding the config file

## Step 2: Install Required Dependencies

```bash
# Install Node.js if not already installed
# Download from https://nodejs.org/

# Install Python for voice capabilities
# Download from https://python.org/

# Install required packages
npm install -g @modelcontextprotocol/server-filesystem
npm install -g @modelcontextprotocol/server-memory
npm install -g @modelcontextprotocol/server-web-search
```

## Step 3: Voice Setup (Local Models)

### Speech-to-Text (Whisper)
```bash
pip install openai-whisper
pip install torch
pip install torchaudio
```

### Text-to-Speech (PiperTTS)
```bash
# Download PiperTTS
# Visit: https://github.com/rhasspy/piper
```

## Step 4: API Keys Setup

Update the following in your config:
- `BRAVE_API_KEY`: Get from [Brave Search API](https://brave.com/search/api/)
- `GITHUB_PERSONAL_ACCESS_TOKEN`: Create at GitHub Settings > Developer settings
- `SLACK_BOT_TOKEN` & `SLACK_APP_TOKEN`: Create at Slack API

## Step 5: Custom Voice Interface

We'll create a Python script that:
1. Listens for wake word ("Jarvis")
2. Records audio
3. Transcribes with Whisper
4. Sends to Claude via MCP
5. Speaks response with PiperTTS

## Next Steps

1. Complete Claude Desktop setup
2. Install dependencies
3. Set up voice models
4. Create custom automation scripts
5. Test the full system
