#!/usr/bin/env python3
"""
Jarvis AI Agent - Dependency Installer
Automatically installs all required dependencies for the Jarvis system
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔧 {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python():
    """Check if Python is installed"""
    print("🐍 Checking Python installation...")
    try:
        version = sys.version_info
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} found")
        return True
    except:
        print("❌ Python not found. Please install Python from https://python.org/")
        return False

def check_node():
    """Check if Node.js is installed"""
    print("📦 Checking Node.js installation...")
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        print(f"✅ Node.js {result.stdout.strip()} found")
        return True
    except:
        print("❌ Node.js not found. Please install Node.js from https://nodejs.org/")
        return False

def install_python_packages():
    """Install required Python packages"""
    packages = [
        "openai-whisper",
        "torch",
        "torchaudio", 
        "sounddevice",
        "numpy",
        "scipy",
        "pyaudio",
        "pvporcupine",  # For wake word detection
        "pyttsx3",       # Fallback TTS
        "requests",
        "python-dotenv"
    ]
    
    for package in packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"⚠️  Failed to install {package}. You may need to install it manually.")

def install_npm_packages():
    """Install required NPM packages"""
    packages = [
        "@modelcontextprotocol/server-filesystem",
        "@modelcontextprotocol/server-memory", 
        "@modelcontextprotocol/server-web-search",
        "@modelcontextprotocol/server-brave-search",
        "@modelcontextprotocol/server-github",
        "@modelcontextprotocol/server-slack",
        "@modelcontextprotocol/server-postgres"
    ]
    
    for package in packages:
        if not run_command(f"npm install -g {package}", f"Installing {package}"):
            print(f"⚠️  Failed to install {package}. You may need to install it manually.")

def create_directories():
    """Create necessary directories"""
    dirs = [
        "logs",
        "data", 
        "models",
        "scripts",
        "config"
    ]
    
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"📁 Created directory: {dir_name}")

def main():
    """Main installation function"""
    print("🚀 Jarvis AI Agent - Dependency Installer")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python():
        return False
    
    if not check_node():
        return False
    
    # Create directories
    create_directories()
    
    # Install packages
    print("\n📦 Installing Python packages...")
    install_python_packages()
    
    print("\n📦 Installing NPM packages...")
    install_npm_packages()
    
    print("\n✅ Installation completed!")
    print("\n📋 Next steps:")
    print("1. Update claude_desktop_config.json with your API keys")
    print("2. Copy the config to your Claude Desktop directory")
    print("3. Run the voice_interface.py script to start Jarvis")
    
    return True

if __name__ == "__main__":
    main()
