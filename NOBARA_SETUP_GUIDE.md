# Complete Setup Guide - Nobara Linux (Fresh Install)

## 🎯 What We're Setting Up

**For:** Local web scraping with Playwright (ARES dashboard automation)

**You'll Get:**
- ✅ Python environment with best practices
- ✅ Playwright with Chromium browser
- ✅ Google Drive access for cookies/output
- ✅ VS Code optimized for Python
- ✅ Ready for complex scripts

---

## 📋 Part 1: System Prerequisites

### **Step 1: Update System**

```bash
# Update Nobara (Fedora-based)
sudo dnf update -y

# Install development tools
sudo dnf groupinstall "Development Tools" -y

# Install Python development headers
sudo dnf install python3-devel python3-pip -y
```

### **Step 2: Install Python 3.11+ (if needed)**

```bash
# Check Python version
python3 --version

# If < 3.11, install latest:
sudo dnf install python3.11 -y

# Make it default (optional)
sudo alternatives --set python3 /usr/bin/python3.11
```

### **Step 3: Install System Libraries for Playwright**

```bash
# Playwright needs these system libraries
sudo dnf install -y \
    alsa-lib \
    atk \
    at-spi2-atk \
    cups-libs \
    cairo-gobject \
    dbus-glib \
    gtk3 \
    libdrm \
    libgbm \
    libxkbcommon \
    libxcomposite \
    libxdamage \
    libxrandr \
    mesa-libgbm \
    nss \
    pango \
    xorg-x11-server-Xvfb
```

---

## 📦 Part 2: Python Environment Setup

### **Step 1: Install pipenv or venv (Recommended)**

**Option A: Using venv (Built-in, simpler):**

```bash
cd ~/projects/your-scraping-project

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Your prompt should show (venv) now
```

**Option B: Using pipenv (Better dependency management):**

```bash
# Install pipenv
pip3 install --user pipenv

# Add to PATH (add to ~/.bashrc)
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# In your project directory
cd ~/projects/your-scraping-project
pipenv install
pipenv shell
```

**I recommend venv for simplicity!**

---

### **Step 2: Install Python Dependencies**

```bash
# Make sure venv is activated!
# (venv) should be in your prompt

# Install core dependencies
pip install --upgrade pip
pip install playwright
pip install python-docx
pip install pandas
pip install openpyxl  # For Excel support
pip install requests

# Install Playwright browsers
playwright install chromium

# Install system dependencies for browsers
playwright install-deps chromium
```

---

## 🔧 Part 3: Google Drive Access

**Two Options:**

### **Option A: rclone (Recommended for automation)**

```bash
# Install rclone
sudo dnf install rclone -y

# Configure Google Drive
rclone config

# Follow prompts:
# n) New remote
# name> gdrive
# Storage> drive (Google Drive)
# client_id> (leave blank, press Enter)
# client_secret> (leave blank, press Enter)
# scope> 1 (Full access)
# root_folder_id> (leave blank)
# service_account_file> (leave blank)
# y) Yes (auto config in browser)
# [Browser opens - login to Google]
# y) Yes (confirm)
# q) Quit config

# Test it
rclone ls gdrive:

# Create mount point
mkdir -p ~/GoogleDrive

# Mount Google Drive
rclone mount gdrive: ~/GoogleDrive --daemon

# Auto-mount on startup (optional)
echo 'rclone mount gdrive: ~/GoogleDrive --daemon' >> ~/.bashrc
```

### **Option B: google-drive-ocamlfuse (Alternative)**

```bash
sudo dnf install google-drive-ocamlfuse -y
mkdir -p ~/GoogleDrive
google-drive-ocamlfuse ~/GoogleDrive
```

---

## 💻 Part 4: VS Code Setup for Python

### **Step 1: Install Extensions**

Open VS Code, install these extensions:

1. **Python** (by Microsoft) - Essential
2. **Pylance** (by Microsoft) - Better IntelliSense
3. **Python Debugger** (by Microsoft) - Debugging
4. **autoDocstring** - Auto-generate docstrings
5. **Black Formatter** - Code formatting
6. **GitLens** - Git integration
7. **Error Lens** - Inline errors

### **Step 2: Configure VS Code Settings**

Create `.vscode/settings.json` in your project:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python",
  "python.formatting.provider": "black",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "editor.formatOnSave": true,
  "editor.rulers": [88],
  "files.trimTrailingWhitespace": true,
  "files.insertFinalNewline": true,
  "[python]": {
    "editor.tabSize": 4,
    "editor.insertSpaces": true,
    "editor.defaultFormatter": "ms-python.black-formatter"
  }
}
```

### **Step 3: Create .gitignore**

```bash
# In your project root
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
.venv/

# Secrets
.env
config.json
*cookies*.json
*password*

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Project specific
debug_*.png
login_*.png
*.log
EOF
```

---

## 🗂️ Part 5: Project Structure (Best Practice)

```
your-scraping-project/
├── venv/                    # Virtual environment (don't commit)
├── .vscode/                 # VS Code settings
│   └── settings.json
├── .gitignore              # Git ignore file
├── README.md               # Project documentation
├── requirements.txt        # Dependencies
├── config.example.json     # Example config (commit this)
├── config.json            # Real config with secrets (don't commit!)
├── src/                   # Source code
│   ├── __init__.py
│   ├── ares_scraper.py   # Main scraper
│   ├── auth.py           # Authentication logic
│   └── utils.py          # Helper functions
├── data/                  # Output data
│   └── .gitkeep
├── logs/                  # Log files
│   └── .gitkeep
└── tests/                 # Test files
    └── test_scraper.py
```

---

## 🔐 Part 6: Configuration Management

### **Create config.example.json:**

```json
{
  "credentials": {
    "google_email": "your-email@frostdesigngroup.com",
    "google_password": "your-password-here"
  },
  "project": {
    "target_project": "GCash: UI Staff Augmentation 2024-2026"
  },
  "paths": {
    "cookies_file": "/home/youruser/GoogleDrive/My Drive/.ares_cookies.json",
    "output_folder": "/home/youruser/GoogleDrive/My Drive/ARES_Data"
  },
  "browser": {
    "headless": false,
    "timeout": 30000
  }
}
```

### **Create config.json (your real config):**

```bash
# Copy example to real config
cp config.example.json config.json

# Edit with your actual credentials
nano config.json  # or use VS Code
```

### **Load config in script:**

```python
import json

def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

config = load_config()
email = config['credentials']['google_email']
```

---

## 📝 Part 7: Create requirements.txt

```bash
# Generate requirements.txt
pip freeze > requirements.txt

# Or manually create it:
cat > requirements.txt << 'EOF'
playwright==1.40.0
python-docx==1.1.0
pandas==2.1.3
openpyxl==3.1.2
requests==2.31.0
EOF
```

**Future projects can install with:**
```bash
pip install -r requirements.txt
```

---

## 🚀 Part 8: Quick Start Script

Create `setup.sh` for easy setup:

```bash
#!/bin/bash

echo "🚀 Setting up ARES Scraper..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
playwright install-deps chromium

# Create directories
mkdir -p data logs

# Check Google Drive mount
if [ -d "$HOME/GoogleDrive" ]; then
    echo "✓ Google Drive mounted"
else
    echo "⚠️  Google Drive not mounted - run: rclone mount gdrive: ~/GoogleDrive --daemon"
fi

echo "✅ Setup complete!"
echo "Run: source venv/bin/activate"
```

Make it executable:
```bash
chmod +x setup.sh
./setup.sh
```

---

## 🔍 Part 9: Verify Installation

```bash
# Activate virtual environment
source venv/bin/activate

# Check Python
python --version  # Should be 3.11+

# Check Playwright
playwright --version

# Check installed packages
pip list

# Test Playwright
python -c "from playwright.sync_api import sync_playwright; print('✓ Playwright works!')"

# Check Google Drive
ls ~/GoogleDrive/
```

---

## 🎯 Part 10: Running Scripts

### **Development Mode:**

```bash
# In VS Code terminal
source venv/bin/activate
python src/ares_scraper.py
```

### **Background Mode:**

```bash
# Run in background with logging
nohup python src/ares_scraper.py > logs/scraper.log 2>&1 &

# Check logs
tail -f logs/scraper.log
```

### **Scheduled Runs (cron):**

```bash
# Edit crontab
crontab -e

# Add daily run at 9 AM
0 9 * * * cd /home/youruser/projects/scraping && /home/youruser/projects/scraping/venv/bin/python src/ares_scraper.py >> logs/cron.log 2>&1
```

---

## 💡 Part 11: Debugging Tips

### **VS Code Debugging:**

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Current File",
      "type": "python",
      "request": "launch",
      "program": "${file}",
      "console": "integratedTerminal",
      "env": {
        "DISPLAY": ":0"
      }
    },
    {
      "name": "Python: ARES Scraper",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/src/ares_scraper.py",
      "console": "integratedTerminal"
    }
  ]
}
```

**Then:** Press F5 to debug!

### **Interactive Debugging:**

```python
# Add to your code
import pdb; pdb.set_trace()  # Breakpoint

# Or use VS Code breakpoints (click left of line number)
```

### **Playwright Inspector:**

```bash
# Run with inspector
PWDEBUG=1 python src/ares_scraper.py

# Browser will pause at each action
# You can step through, inspect, and test selectors
```

---

## 🛡️ Part 12: Security Best Practices

### **Don't Commit Secrets:**

```bash
# Add to .gitignore
echo "config.json" >> .gitignore
echo "*password*" >> .gitignore
echo "*cookies*.json" >> .gitignore
```

### **Use Environment Variables (Better):**

```bash
# Create .env file
cat > .env << 'EOF'
GOOGLE_EMAIL=your-email@frostdesigngroup.com
GOOGLE_PASSWORD=your-password
COOKIES_FILE=/home/youruser/GoogleDrive/My Drive/.ares_cookies.json
EOF

# Add to .gitignore
echo ".env" >> .gitignore

# Install python-dotenv
pip install python-dotenv

# Use in script:
from dotenv import load_dotenv
import os

load_dotenv()
email = os.getenv('GOOGLE_EMAIL')
password = os.getenv('GOOGLE_PASSWORD')
```

---

## 🔥 Part 13: Performance Tips

### **1. Use SSD for Virtual Environment:**

```bash
# If you have separate SSD
ln -s /mnt/ssd/venv ~/projects/scraping/venv
```

### **2. Browser Optimization:**

```python
browser = p.chromium.launch(
    headless=False,
    args=[
        '--disable-gpu',
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-extensions',
        '--disable-background-networking'
    ]
)
```

### **3. Parallel Processing:**

```python
import concurrent.futures

def scrape_project(project):
    # Scrape one project
    pass

projects = ["Project A", "Project B", "Project C"]

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    results = executor.map(scrape_project, projects)
```

---

## 📊 Part 14: Monitoring & Logging

### **Setup Logging:**

```python
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/scraper_{datetime.now():%Y%m%d}.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Use in code
logger.info("Starting scraper")
logger.error(f"Failed to find project: {e}")
```

### **Monitor System Resources:**

```bash
# Install htop
sudo dnf install htop -y

# Monitor while scraping
htop

# Check memory usage
free -h

# Check disk space
df -h
```

---

## 🎓 Part 15: Learning Resources

### **Bookmark These:**

- **Playwright Docs:** https://playwright.dev/python/
- **Python Packaging:** https://packaging.python.org/
- **VS Code Python:** https://code.visualstudio.com/docs/python/python-tutorial

### **Practice Projects:**

1. Scrape a news website
2. Automate form filling
3. Monitor price changes
4. Build a job board aggregator

---

## ✅ Quick Checklist

Before running the scraper, verify:

- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Playwright browsers installed (`playwright install chromium`)
- [ ] Google Drive mounted (`ls ~/GoogleDrive/`)
- [ ] Config file created (`config.json` exists)
- [ ] Credentials updated in config
- [ ] Paths updated for your system
- [ ] `.gitignore` configured
- [ ] VS Code extensions installed

---

## 🚨 Common Issues & Fixes

### **Issue: "playwright: command not found"**

```bash
# Make sure venv is activated
source venv/bin/activate

# Reinstall
pip install playwright
playwright install chromium
```

### **Issue: "Browser failed to launch"**

```bash
# Install system dependencies
playwright install-deps chromium

# Check display
echo $DISPLAY  # Should show :0 or :1

# If empty, set it
export DISPLAY=:0
```

### **Issue: "Permission denied" on Google Drive**

```bash
# Remount
fusermount -u ~/GoogleDrive
rclone mount gdrive: ~/GoogleDrive --daemon

# Check permissions
ls -la ~/GoogleDrive/
```

### **Issue: Import errors**

```bash
# Make sure venv is activated!
which python  # Should show .../venv/bin/python

# Reinstall in venv
pip install --force-reinstall playwright python-docx
```

---

## 🎉 You're Ready!

**Next steps:**
1. Copy the local scraper script (next file)
2. Update paths in the script
3. Run it!

**Your development environment is now:**
- ✅ Professional
- ✅ Secure
- ✅ Scalable
- ✅ Ready for complex projects

**Happy scraping!** 🚀
