#!/usr/bin/env python3
"""
Jarvis AI Agent - Voice Interface
Advanced voice-activated AI assistant with local STT/TTS capabilities
"""

import os
import sys
import json
import time
import threading
import queue
import wave
import numpy as np
from pathlib import Path
from datetime import datetime
import logging

# Voice processing imports
try:
    import whisper
    import sounddevice as sd
    import soundfile as sf
    import pvporcupine
    import pyttsx3
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Please run: python install_dependencies.py")
    sys.exit(1)

class JarvisVoiceInterface:
    """Main Jarvis voice interface class"""
    
    def __init__(self, config_path="config/jarvis_config.json"):
        self.config = self.load_config(config_path)
        self.setup_logging()
        
        # Initialize components
        self.whisper_model = None
        self.porcupine_handle = None
        self.tts_engine = None
        self.audio_queue = queue.Queue()
        self.is_running = False
        
        # Audio settings
        self.sample_rate = 16000
        self.channels = 1
        self.chunk_duration = 2  # seconds
        
        self.setup_voice_components()
        
    def load_config(self, config_path):
        """Load configuration from file"""
        default_config = {
            "wake_word": "Jarvis",
            "whisper_model": "base",
            "tts_voice": "default",
            "audio_device": None,
            "sensitivity": 0.5,
            "log_level": "INFO"
        }
        
        try:
            if Path(config_path).exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                return {**default_config, **config}
            else:
                # Create default config
                Path(config_path).parent.mkdir(exist_ok=True)
                with open(config_path, 'w') as f:
                    json.dump(default_config, f, indent=2)
                return default_config
        except Exception as e:
            print(f"⚠️  Config loading error: {e}")
            return default_config
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_level = getattr(logging, self.config.get("log_level", "INFO"))
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/jarvis.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_voice_components(self):
        """Initialize voice processing components"""
        try:
            # Load Whisper model
            self.logger.info(f"Loading Whisper model: {self.config['whisper_model']}")
            self.whisper_model = whisper.load_model(self.config['whisper_model'])
            
            # Initialize TTS
            self.logger.info("Initializing TTS engine")
            self.tts_engine = pyttsx3.init()
            voices = self.tts_engine.getProperty('voices')
            if voices:
                self.tts_engine.setProperty('voice', voices[0].id)
            
            # Setup wake word detection (if Porcupine API key is available)
            try:
                self.porcupine_handle = pvporcupine.create(
                    keywords=[self.config["wake_word"]],
                    sensitivities=[self.config["sensitivity"]]
                )
                self.logger.info("Wake word detection enabled")
            except:
                self.logger.warning("Wake word detection not available - using push-to-talk")
                self.porcupine_handle = None
                
        except Exception as e:
            self.logger.error(f"Voice setup error: {e}")
            raise
    
    def listen_for_wake_word(self):
        """Continuously listen for wake word"""
        if not self.porcupine_handle:
            self.logger.info("Wake word detection not available. Press Enter to speak...")
            return
        
        def audio_callback(indata, frames, time, status):
            """Audio callback for wake word detection"""
            if status:
                self.logger.warning(f"Audio callback status: {status}")
            
            try:
                pcm = np.frombuffer(indata, dtype=np.int16)
                result = self.porcupine_handle.process(pcm)
                if result >= 0:
                    self.logger.info("Wake word detected!")
                    self.audio_queue.put(("wake_word", None))
            except Exception as e:
                self.logger.error(f"Audio processing error: {e}")
        
        try:
            with sd.RawInputStream(
                samplerate=self.porcupine_handle.sample_rate,
                channels=1,
                dtype=np.int16,
                callback=audio_callback
            ):
                self.logger.info(f"Listening for wake word: '{self.config['wake_word']}'")
                while self.is_running:
                    time.sleep(0.1)
        except Exception as e:
            self.logger.error(f"Wake word listening error: {e}")
    
    def record_audio(self, duration=10):
        """Record audio from microphone"""
        self.logger.info(f"Recording for {duration} seconds...")
        
        try:
            audio_data = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=np.float32
            )
            sd.wait()  # Wait for recording to complete
            
            self.logger.info("Recording complete")
            return audio_data
        except Exception as e:
            self.logger.error(f"Recording error: {e}")
            return None
    
    def transcribe_audio(self, audio_data):
        """Transcribe audio using Whisper"""
        try:
            self.logger.info("Transcribing audio...")
            
            # Downsample if needed to reduce memory usage
            if len(audio_data) > self.sample_rate * 30:  # Limit to 30 seconds
                audio_data = audio_data[-self.sample_rate * 30:]
            
            # Ensure audio is float32 for Whisper
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # Normalize audio to [-1, 1] range
            if np.max(np.abs(audio_data)) > 1.0:
                audio_data = audio_data / np.max(np.abs(audio_data))
            
            result = self.whisper_model.transcribe(audio_data)
            text = result["text"].strip()
            self.logger.info(f"Transcription: '{text}'")
            return text
        except Exception as e:
            self.logger.error(f"Transcription error: {e}")
            return None
    
    def speak_text(self, text):
        """Convert text to speech"""
        try:
            self.logger.info(f"Speaking: '{text}'")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.logger.error(f"TTS error: {e}")
            print(f"Jarvis: {text}")  # Fallback to console
    
    def process_command(self, command):
        """Process voice command and generate response"""
        # This is where you'll integrate with Claude via MCP
        # For now, we'll use simple rule-based responses
        
        command_lower = command.lower()
        
        if "hello" in command_lower or "hi" in command_lower:
            response = "Hello! I'm Jarvis, your AI assistant. How can I help you today?"
        
        elif "time" in command_lower:
            current_time = datetime.now().strftime("%I:%M %p")
            response = f"The current time is {current_time}."
        
        elif "date" in command_lower:
            current_date = datetime.now().strftime("%A, %B %d, %Y")
            response = f"Today is {current_date}."
        
        elif "help" in command_lower:
            response = """I can help you with various tasks:
            - Check the time and date
            - Search the web
            - Manage your files
            - Send emails
            - Control smart home devices
            - And much more! Just ask me what you need."""
        
        elif "stop" in command_lower or "exit" in command_lower:
            response = "Goodbye! Shutting down."
            self.is_running = False
        
        else:
            response = f"I heard you say: '{command}'. I'm still learning how to respond to that. You can integrate me with Claude via MCP for more advanced responses."
        
        return response
    
    def run_continuous_listening(self):
        """Run continuous listening mode"""
        print("\n🎤 Jarvis Voice Interface - Continuous Listening Mode")
        print("Say 'Jarvis' to activate, or just start talking")
        print("Say 'stop listening' or 'exit' to quit")
        print("-" * 50)
        
        # Continuous audio buffer
        audio_buffer = []
        is_speaking = False
        silence_threshold = 0.01
        silence_duration = 2.0  # seconds of silence before processing
        
        def audio_callback(indata, frames, time, status):
            """Continuous audio callback"""
            if status:
                self.logger.warning(f"Audio callback status: {status}")
            
            # Calculate volume
            volume = np.sqrt(np.mean(indata**2))
            audio_buffer.extend(indata.flatten())
            
            nonlocal is_speaking
            
            if volume > silence_threshold:
                is_speaking = True
            elif is_speaking:
                # Check if we have enough silence to process
                if len(audio_buffer) > self.sample_rate * silence_duration:
                    # Convert buffer to numpy array
                    audio_data = np.array(audio_buffer[-self.sample_rate * 10:])  # Last 10 seconds
                    
                    # Process in background thread
                    threading.Thread(
                        target=self.process_audio_chunk,
                        args=(audio_data,),
                        daemon=True
                    ).start()
                    
                    # Clear buffer
                    audio_buffer.clear()
                    is_speaking = False
        
        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=np.float32,
                callback=audio_callback
            ):
                self.logger.info("Continuous listening started...")
                
                while self.is_running:
                    time.sleep(0.1)
                    
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        finally:
            self.stop()
    
    def process_audio_chunk(self, audio_data):
        """Process audio chunk for speech recognition"""
        try:
            # Transcribe
            command = self.transcribe_audio(audio_data)
            if not command:
                return
            
            command_lower = command.lower()
            
            # Check for exit commands
            if any(exit_word in command_lower for exit_word in ["stop listening", "exit", "quit", "shutdown"]):
                self.speak_text("Goodbye! Shutting down.")
                self.is_running = False
                return
            
            # Process command
            response = self.process_command(command)
            
            # Speak response
            self.speak_text(response)
            
        except Exception as e:
            self.logger.error(f"Audio processing error: {e}")
    
    def run_wake_word_mode(self):
        """Run with wake word detection"""
        print(f"\n🎤 Jarvis Voice Interface - Wake Word Mode")
        print(f"Say '{self.config['wake_word']}' to activate")
        print("Press Ctrl+C to exit")
        print("-" * 50)
        
        # Start wake word detection in background
        wake_word_thread = threading.Thread(target=self.listen_for_wake_word)
        wake_word_thread.daemon = True
        wake_word_thread.start()
        
        while self.is_running:
            try:
                # Wait for wake word
                signal, data = self.audio_queue.get(timeout=1)
                
                if signal == "wake_word":
                    self.speak_text("Yes? How can I help you?")
                    
                    # Record command
                    audio_data = self.record_audio(self.chunk_duration)
                    if audio_data is None:
                        continue
                    
                    # Transcribe
                    command = self.transcribe_audio(audio_data)
                    if not command:
                        self.speak_text("I didn't catch that. Could you please repeat?")
                        continue
                    
                    # Process command
                    response = self.process_command(command)
                    
                    # Speak response
                    self.speak_text(response)
                    
            except queue.Empty:
                continue
            except KeyboardInterrupt:
                break
    
    def start(self):
        """Start the Jarvis voice interface"""
        self.logger.info("Starting Jarvis Voice Interface")
        self.is_running = True
        
        try:
            if self.porcupine_handle:
                self.run_wake_word_mode()
            else:
                self.run_continuous_listening()  # Changed to continuous listening
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the voice interface"""
        self.logger.info("Stopping Jarvis Voice Interface")
        self.is_running = False
        
        if self.porcupine_handle:
            self.porcupine_handle.delete()
        
        print("\n👋 Jarvis shutting down. Goodbye!")

def main():
    """Main entry point"""
    try:
        jarvis = JarvisVoiceInterface()
        jarvis.start()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
