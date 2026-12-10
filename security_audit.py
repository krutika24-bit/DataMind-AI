import os, sys

path = r'c:\Users\USER\.cline\data\workspaces\chat\DataMind-AI'
sys.path.insert(0, path)

# Read all .py files and check for hardcoded secrets
secret_patterns = ['sk-or-', 'API_KEY', 'api_key', 'TOKEN', 'token', 'password', 'secret']
found_secrets = []

for root, dirs, files in os.walk(path):
    if 'venv' in root:
        continue
    dirs[:] = [d for d in dirs if d != 'venv']
    for f in files:
        if not f.endswith('.py'):
            continue
        full = os.path.join(root, f)
        try:
            with open(full) as fh:
                for i, line in enumerate(fh, 1):
                    stripped = line.strip()
                    for pattern in secret_patterns:
                        if pattern.lower() in stripped.lower():
                            if '=' in stripped or pattern in stripped.upper():
                                found_secrets.append((full, i, stripped[:100]))
        except:
            pass

if found_secrets:
    print("Potential secrets found:")
    for f, line_num, content in found_secrets:
        print(f"  {os.path.relpath(f, path)}:{line_num}: {content}")
else:
    print("No obvious hardcoded secrets found in .py files")

# Check .env file
env_path = os.path.join(path, '.env')
if os.path.exists(env_path):
    print(f"\n.env file exists")
    with open(env_path) as f:
        content = f.read()
    if 'sk-or-' in content and 'your_openrouter' not in content.lower():
        print("  WARNING: .env appears to contain a real OpenRouter API key")
    else:
        print("  .env appears to have placeholder values only")

# Check secrets.toml
secrets_path = os.path.join(path, '.streamlit', 'secrets.toml')
if os.path.exists(secrets_path):
    print(f"\n.streamlit/secrets.toml exists")
    with open(secrets_path) as f:
        content = f.read()
    if 'sk-or-' in content:
        print("  WARNING: secrets.toml contains API key")
    else:
        print("  secrets.toml appears to have placeholder values")