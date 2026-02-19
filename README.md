# 🤖 Jarvis AI Agent

Transform your laptop into an advanced AI assistant with voice capabilities using Claude Desktop and MCP.

## 🚀 Quick Start

1. **Install Dependencies**
   ```bash
   python install_dependencies.py
   ```

2. **Configure Claude Desktop**
   - Copy `claude_desktop_config.json` to your Claude Desktop config directory
   - Update API keys in the config file

3. **Start Voice Interface**
   ```bash
   python voice_interface.py
   ```

## 📁 Project Structure

```
MCP/
├── claude_desktop_config.json    # Claude Desktop MCP configuration
├── voice_interface.py            # Main voice interface with STT/TTS
├── custom_mcp_servers.py         # System control MCP server
├── automation_scripts.py         # Automation and task management
├── install_dependencies.py        # Automated dependency installer
├── requirements.txt              # Python dependencies
├── setup_instructions.md         # Detailed setup guide
├── config/                      # Configuration files
├── logs/                        # Log files
├── data/                        # Data storage
└── scripts/                     # Additional scripts
```

## 🎯 Features

- **Voice Control**: Local STT (Whisper) + TTS
- **System Control**: Process management, disk usage, network info
- **Automation**: Scheduled tasks, quick actions, reminders
- **MCP Integration**: Filesystem, memory, web search, GitHub, Slack
- **Smart Assistant**: Context-aware responses via Claude

## 🔧 Configuration

Update `claude_desktop_config.json` with your API keys:
- Brave Search API
- GitHub Personal Access Token
- Slack Bot/App Tokens

## 🗣️ Voice Commands

- "Jarvis" (wake word)
- "What time is it?"
- "Start focus mode"
- "Send email to..."
- "Lock computer"
- "System cleanup"

## 📚 Next Steps

1. Complete Claude Desktop setup
2. Configure API keys
3. Test voice interface
4. Customize automation rules
5. Add custom MCP servers

## 🛠️ Troubleshooting

- Ensure Python 3.8+ and Node.js installed
- Check microphone permissions
- Verify API keys are correct
- Review log files in `logs/` directory
