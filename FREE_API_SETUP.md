# 🆓 Free API Keys Setup Guide

## What's Free vs Paid

### ✅ FREE Services (No payment required)
- **Claude Desktop**: Free tier available
- **Filesystem Access**: Completely free
- **Memory Server**: Completely free  
- **System Control**: Completely free (local)
- **Voice Interface**: Uses local models (free)
- **GitHub Integration**: Free tier available
- **Brave Search**: Free tier with generous limits

### 💰 OPTIONAL Paid Services
- **Slack Integration**: Requires workspace (may be free for personal use)
- **PostgreSQL Database**: Free if self-hosted
- **Premium TTS**: Optional upgrade

## Free API Setup

### 1. Brave Search API (Free)
1. Go to [Brave Search API](https://brave.com/search/api/)
2. Sign up for free account
3. Get your API key
4. Replace `your_free_brave_api_key_here` in config

**Free Tier**: 2,000 searches per month

### 2. GitHub Token (Free)
1. Go to [GitHub Settings](https://github.com/settings/tokens)
2. Click "Generate new token (classic)"
3. Select scopes: `repo`, `read:user`, `user:email`
4. Generate token
5. Replace `your_free_github_token_here` in config

**Free Tier**: 5,000 requests per hour

## Configuration Steps

1. **Update the config file** with your free API keys
2. **Copy to Claude Desktop directory**:
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
3. **Restart Claude Desktop**

## Start Using Jarvis

```bash
# Start the voice interface
python voice_interface.py
```

## What You Get for Free

- 🎤 Voice commands with local STT/TTS
- 📁 File system management
- 🧠 Persistent memory
- 🔍 Web search (2,000 searches/month)
- 🐙 GitHub repository management
- 💻 System control and monitoring
- ⚡ Automation and scheduling
- 📅 Reminders and notifications

## No API Keys Needed

These work immediately without any setup:
- Filesystem access
- Memory server
- System control
- Voice interface
- Automation scripts

Just run `python voice_interface.py` and start talking!
