"""Automated startup script for Streamlit app"""
import os
import subprocess
import sys

# Step 1: Create credentials file
print("🔧 Setting up Streamlit credentials...")
streamlit_dir = os.path.expanduser("~/.streamlit")
os.makedirs(streamlit_dir, exist_ok=True)

credentials_path = os.path.join(streamlit_dir, "credentials.toml")
with open(credentials_path, 'w') as f:
    f.write('email = ""\n')
print("✅ Credentials file created")

# Step 2: Start Streamlit app
print("\n🚀 Starting Provider Data Validation Agent...")
print("📍 App will be available at: http://localhost:8501")
print("⚠️  Press Ctrl+C to stop the server\n")

# Run streamlit
try:
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.port", "8501",
        "--server.headless", "true"
    ])
except KeyboardInterrupt:
    print("\n\n👋 Server stopped by user")

