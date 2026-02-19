#!/usr/bin/env python3
"""
Jarvis AI Agent - Custom MCP Servers
Advanced system control and automation servers for Jarvis
"""

import asyncio
import json
import subprocess
import platform
import os
import psutil
from pathlib import Path
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)

class SystemControlServer:
    """MCP Server for system control and monitoring"""
    
    def __init__(self):
        self.server = Server("jarvis-system-control")
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup MCP server handlers"""
        
        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """List available system control tools"""
            return [
                Tool(
                    name="get_system_info",
                    description="Get comprehensive system information",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="get_running_processes",
                    description="Get list of running processes",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of processes to return",
                                "default": 20
                            }
                        },
                        "required": []
                    }
                ),
                Tool(
                    name="kill_process",
                    description="Kill a process by name or PID",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "identifier": {
                                "type": "string",
                                "description": "Process name or PID"
                            }
                        },
                        "required": ["identifier"]
                    }
                ),
                Tool(
                    name="start_application",
                    description="Start an application",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "application": {
                                "type": "string",
                                "description": "Application name or path"
                            },
                            "arguments": {
                                "type": "string",
                                "description": "Command line arguments"
                            }
                        },
                        "required": ["application"]
                    }
                ),
                Tool(
                    name="get_disk_usage",
                    description="Get disk usage information",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string",
                                "description": "Path to check (default: root)",
                                "default": "/"
                            }
                        },
                        "required": []
                    }
                ),
                Tool(
                    name="get_network_info",
                    description="Get network information",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="empty_recycle_bin",
                    description="Empty the recycle bin/trash",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="lock_computer",
                    description="Lock the computer",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="shutdown_computer",
                    description="Shutdown the computer",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "delay": {
                                "type": "integer",
                                "description": "Delay in seconds before shutdown",
                                "default": 0
                            }
                        },
                        "required": []
                    }
                )
            ]
        
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls"""
            try:
                if name == "get_system_info":
                    return await self.get_system_info()
                elif name == "get_running_processes":
                    return await self.get_running_processes(arguments.get("limit", 20))
                elif name == "kill_process":
                    return await self.kill_process(arguments["identifier"])
                elif name == "start_application":
                    return await self.start_application(
                        arguments["application"],
                        arguments.get("arguments", "")
                    )
                elif name == "get_disk_usage":
                    return await self.get_disk_usage(arguments.get("path", "/"))
                elif name == "get_network_info":
                    return await self.get_network_info()
                elif name == "empty_recycle_bin":
                    return await self.empty_recycle_bin()
                elif name == "lock_computer":
                    return await self.lock_computer()
                elif name == "shutdown_computer":
                    return await self.shutdown_computer(arguments.get("delay", 0))
                else:
                    return [TextContent(type="text", text=f"Unknown tool: {name}")]
            except Exception as e:
                return [TextContent(type="text", text=f"Error: {str(e)}")]
    
    async def get_system_info(self) -> List[TextContent]:
        """Get comprehensive system information"""
        try:
            system = platform.system()
            version = platform.version()
            machine = platform.machine()
            processor = platform.processor()
            
            # CPU info
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            # Memory info
            memory = psutil.virtual_memory()
            
            # Boot time
            boot_time = psutil.boot_time()
            boot_datetime = psutil.boot_time()
            
            info = f"""
System Information:
- OS: {system} {version}
- Machine: {machine}
- Processor: {processor}
- CPU Usage: {cpu_percent}%
- CPU Cores: {cpu_count}
- CPU Frequency: {cpu_freq.current:.2f} MHz if cpu_freq else "N/A"
- Memory Usage: {memory.percent}%
- Memory Total: {memory.total / (1024**3):.2f} GB
- Memory Available: {memory.available / (1024**3):.2f} GB
- Boot Time: {boot_datetime}
"""
            return [TextContent(type="text", text=info)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error getting system info: {str(e)}")]
    
    async def get_running_processes(self, limit: int = 20) -> List[TextContent]:
        """Get list of running processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
            
            result = "Running Processes (Top {}):\n".format(limit)
            result += "{:<8} {:<30} {:<10} {:<10}\n".format("PID", "NAME", "CPU%", "MEM%")
            result += "-" * 60 + "\n"
            
            for proc in processes[:limit]:
                result += "{:<8} {:<30} {:<10.1f} {:<10.1f}\n".format(
                    proc['pid'],
                    proc['name'][:29] if proc['name'] else "N/A",
                    proc['cpu_percent'] or 0,
                    proc['memory_percent'] or 0
                )
            
            return [TextContent(type="text", text=result)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error getting processes: {str(e)}")]
    
    async def kill_process(self, identifier: str) -> List[TextContent]:
        """Kill a process by name or PID"""
        try:
            killed = []
            
            # Try to find by PID first
            try:
                pid = int(identifier)
                proc = psutil.Process(pid)
                proc.terminate()
                killed.append(f"Process {pid} ({proc.name()}) terminated")
            except ValueError:
                # Search by name
                for proc in psutil.process_iter(['pid', 'name']):
                    if proc.info['name'] and identifier.lower() in proc.info['name'].lower():
                        try:
                            psutil.Process(proc.info['pid']).terminate()
                            killed.append(f"Process {proc.info['pid']} ({proc.info['name']}) terminated")
                        except psutil.NoSuchProcess:
                            continue
            
            if killed:
                return [TextContent(type="text", text="Killed processes:\n" + "\n".join(killed))]
            else:
                return [TextContent(type="text", text=f"No process found with identifier: {identifier}")]
                
        except Exception as e:
            return [TextContent(type="text", text=f"Error killing process: {str(e)}")]
    
    async def start_application(self, application: str, arguments: str = "") -> List[TextContent]:
        """Start an application"""
        try:
            if platform.system() == "Windows":
                if arguments:
                    cmd = f'start "" "{application}" {arguments}'
                else:
                    cmd = f'start "" "{application}"'
            else:
                cmd = f"{application} {arguments}" if arguments else application
            
            subprocess.Popen(cmd, shell=True)
            return [TextContent(type="text", text=f"Started application: {application}")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error starting application: {str(e)}")]
    
    async def get_disk_usage(self, path: str = "/") -> List[TextContent]:
        """Get disk usage information"""
        try:
            if platform.system() == "Windows":
                path = path.replace("/", "\\")
            
            usage = psutil.disk_usage(path)
            
            info = f"""
Disk Usage for {path}:
- Total: {usage.total / (1024**3):.2f} GB
- Used: {usage.used / (1024**3):.2f} GB
- Free: {usage.free / (1024**3):.2f} GB
- Usage Percentage: {(usage.used / usage.total) * 100:.1f}%
"""
            return [TextContent(type="text", text=info)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error getting disk usage: {str(e)}")]
    
    async def get_network_info(self) -> List[TextContent]:
        """Get network information"""
        try:
            # Get network interfaces
            interfaces = psutil.net_if_addrs()
            stats = psutil.net_if_stats()
            
            info = "Network Interfaces:\n"
            for interface_name, addresses in interfaces.items():
                info += f"\n{interface_name}:\n"
                if interface_name in stats:
                    stat = stats[interface_name]
                    info += f"  Status: {'Up' if stat.isup else 'Down'}\n"
                    info += f"  Speed: {stat.speed} Mbps\n"
                    info += f"  MTU: {stat.mtu}\n"
                
                for addr in addresses:
                    info += f"  {addr.family.name}: {addr.address}\n"
            
            return [TextContent(type="text", text=info)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error getting network info: {str(e)}")]
    
    async def empty_recycle_bin(self) -> List[TextContent]:
        """Empty the recycle bin/trash"""
        try:
            if platform.system() == "Windows":
                import winshell
                winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
                return [TextContent(type="text", text="Recycle bin emptied")]
            else:
                # For Unix-like systems
                home = Path.home()
                trash_paths = [
                    home / ".local" / "share" / "Trash",
                    home / ".Trash"
                ]
                
                emptied = []
                for trash_path in trash_paths:
                    if trash_path.exists():
                        import shutil
                        shutil.rmtree(trash_path)
                        trash_path.mkdir(exist_ok=True)
                        emptied.append(str(trash_path))
                
                if emptied:
                    return [TextContent(type="text", text=f"Emptied trash directories: {', '.join(emptied)}")]
                else:
                    return [TextContent(type="text", text="No trash directories found")]
                    
        except Exception as e:
            return [TextContent(type="text", text=f"Error emptying recycle bin: {str(e)}")]
    
    async def lock_computer(self) -> List[TextContent]:
        """Lock the computer"""
        try:
            if platform.system() == "Windows":
                subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run("/System/Library/CoreServices/Menu\\ Extras/User.menu/Contents/Resources/CGSession -suspend", shell=True)
            else:  # Linux
                subprocess.run("xdg-screensaver lock", shell=True)
            
            return [TextContent(type="text", text="Computer locked")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error locking computer: {str(e)}")]
    
    async def shutdown_computer(self, delay: int = 0) -> List[TextContent]:
        """Shutdown the computer"""
        try:
            if platform.system() == "Windows":
                cmd = f"shutdown /s /t {delay}"
            elif platform.system() == "Darwin":  # macOS
                cmd = f"shutdown -h +{delay // 60}" if delay > 60 else "shutdown -h now"
            else:  # Linux
                cmd = f"shutdown -h +{delay // 60}" if delay > 60 else "shutdown -h now"
            
            subprocess.run(cmd, shell=True)
            return [TextContent(type="text", text=f"Computer will shutdown in {delay} seconds")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error shutting down computer: {str(e)}")]

async def main():
    """Main entry point for system control server"""
    server = SystemControlServer()
    
    # Run the server
    async with stdio_server() as (read_stream, write_stream):
        await server.server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="jarvis-system-control",
                server_version="1.0.0",
                capabilities=server.server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None,
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
