"""Setup Streamlit credentials to skip email prompt"""
import os

# Create .streamlit directory in user home
streamlit_dir = os.path.expanduser("~/.streamlit")
os.makedirs(streamlit_dir, exist_ok=True)

# Create credentials.toml file
credentials_path = os.path.join(streamlit_dir, "credentials.toml")
with open(credentials_path, 'w') as f:
    f.write('email = ""\n')

print(f"✅ Created credentials file at: {credentials_path}")

