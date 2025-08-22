#!/usr/bin/env python3
"""
Development startup script for CodeMentor
This script helps you start both backend and frontend easily
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

class DevServer:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = False
        
    def start_backend(self):
        """Start the Flask backend"""
        print("🚀 Starting Flask backend...")
        backend_dir = Path("backend")
        
        if not backend_dir.exists():
            print("❌ Backend directory not found!")
            return False
            
        try:
            # Check if virtual environment exists
            venv_path = backend_dir / "venv"
            if venv_path.exists():
                if os.name == 'nt':  # Windows
                    python_path = venv_path / "Scripts" / "python.exe"
                else:  # Unix/Linux/Mac
                    python_path = venv_path / "bin" / "python"
                
                if python_path.exists():
                    print("✅ Using virtual environment")
                    self.backend_process = subprocess.Popen(
                        [str(python_path), "app.py"],
                        cwd=backend_dir,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True
                    )
                else:
                    print("⚠️  Virtual environment found but Python not found, using system Python")
                    self.backend_process = subprocess.Popen(
                        [sys.executable, "app.py"],
                        cwd=backend_dir,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True
                    )
            else:
                print("⚠️  No virtual environment found, using system Python")
                self.backend_process = subprocess.Popen(
                    [sys.executable, "app.py"],
                    cwd=backend_dir,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            # Wait a moment for backend to start
            time.sleep(3)
            
            if self.backend_process.poll() is None:
                print("✅ Backend started successfully on http://localhost:5000")
                return True
            else:
                print("❌ Backend failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Error starting backend: {e}")
            return False
    
    def start_frontend(self):
        """Start the React frontend"""
        print("🚀 Starting React frontend...")
        frontend_dir = Path("frontend")
        
        if not frontend_dir.exists():
            print("❌ Frontend directory not found!")
            return False
            
        try:
            # Check if node_modules exists
            if not (frontend_dir / "node_modules").exists():
                print("📦 Installing frontend dependencies...")
                subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
            
            print("✅ Starting development server...")
            self.frontend_process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=frontend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait a moment for frontend to start
            time.sleep(5)
            
            if self.frontend_process.poll() is None:
                print("✅ Frontend started successfully on http://localhost:5173")
                return True
            else:
                print("❌ Frontend failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Error starting frontend: {e}")
            return False
    
    def stop_servers(self):
        """Stop both backend and frontend servers"""
        print("\n🛑 Stopping servers...")
        self.running = False
        
        if self.backend_process:
            self.backend_process.terminate()
            print("✅ Backend stopped")
            
        if self.frontend_process:
            self.frontend_process.terminate()
            print("✅ Frontend stopped")
    
    def monitor_processes(self):
        """Monitor the running processes"""
        while self.running:
            time.sleep(1)
            
            # Check if processes are still running
            if self.backend_process and self.backend_process.poll() is not None:
                print("❌ Backend process stopped unexpectedly")
                self.running = False
                break
                
            if self.frontend_process and self.frontend_process.poll() is not None:
                print("❌ Frontend process stopped unexpectedly")
                self.running = False
                break
    
    def start(self):
        """Start both servers"""
        print("🎯 CodeMentor Development Server")
        print("=" * 50)
        
        # Start backend
        if not self.start_backend():
            print("💥 Failed to start backend. Exiting...")
            return False
        
        # Start frontend
        if not self.start_frontend():
            print("💥 Failed to start frontend. Exiting...")
            self.stop_servers()
            return False
        
        print("\n🎉 Both servers started successfully!")
        print("📱 Frontend: http://localhost:5173")
        print("🔧 Backend:  http://localhost:5000")
        print("📖 API Docs: http://localhost:5000/")
        print("\nPress Ctrl+C to stop both servers")
        print("=" * 50)
        
        self.running = True
        
        # Start monitoring in a separate thread
        monitor_thread = threading.Thread(target=self.monitor_processes)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Received interrupt signal")
        finally:
            self.stop_servers()
        
        return True

def main():
    """Main function"""
    dev_server = DevServer()
    
    # Set up signal handlers
    def signal_handler(signum, frame):
        print("\n🛑 Received signal, shutting down...")
        dev_server.stop_servers()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start the development server
    success = dev_server.start()
    
    if not success:
        print("💥 Failed to start development server")
        sys.exit(1)

if __name__ == "__main__":
    main() 