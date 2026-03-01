# Quick Start - ARES Scraper on Nobara Linux

## 🚀 Super Quick Setup (5 Minutes)

### **Step 1: Create Project Directory**

```bash
cd ~
mkdir -p projects/ares-scraper
cd projects/ares-scraper
```

### **Step 2: Download Files**

Download these 5 files to your project directory:
1. `setup.sh` - Automated setup script
2. `ares_scraper_nobara.py` - Main scraper
3. `config.example.json` - Configuration template
4. `requirements.txt` - Python dependencies
5. `NOBARA_SETUP_GUIDE.md` - Full documentation

### **Step 3: Run Automated Setup**

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- ✅ Create virtual environment
- ✅ Install Python dependencies
- ✅ Install Playwright + Chromium
- ✅ Create config.json
- ✅ Set up directories

### **Step 4: Configure**

```bash
# Edit config with your credentials
nano config.json
```

Update these fields:
```json
{
  "credentials": {
    "google_email": "miro.gonda@frostdesigngroup.com",
    "google_password": "your-password"
  },
  "paths": {
    "cookies_file": "~/GoogleDrive/My Drive/.ares_cookies.json",
    "output_folder": "~/GoogleDrive/My Drive/ARES_Data"
  }
}
```

### **Step 5: Setup Google Drive (Optional but Recommended)**

```bash
# Install rclone
sudo dnf install rclone -y

# Configure Google Drive
rclone config
# Choose: n) New remote
# Name: gdrive
# Storage: drive (Google Drive)
# Follow prompts and login

# Create mount point
mkdir -p ~/GoogleDrive

# Mount it
rclone mount gdrive: ~/GoogleDrive --daemon

# Verify
ls ~/GoogleDrive/
```

### **Step 6: Run It!**

```bash
# Activate virtual environment
source venv/bin/activate

# Run scraper
python ares_scraper_nobara.py
```

---

## 🎯 What Happens

1. **Browser opens** (you can see it!)
2. **Auto-fills email** from config.json
3. **CAPTCHA appears** → YOU solve it (10 seconds)
4. **Auto-fills password**
5. **Redirects to ARES**
6. **Saves cookies** for next time
7. **Lists all projects**
8. **Finds target project**
9. **Extracts ACTIVE count**
10. **Saves to JSON** in Google Drive

**First run:** ~30 seconds (includes CAPTCHA)  
**Next runs:** ~5 seconds (uses saved cookies!)

---

## 📁 Project Structure After Setup

```
ares-scraper/
├── venv/                      # Virtual environment
├── logs/                      # Log files
│   ├── scraper_20260217.log
│   ├── login_failed.png
│   └── after_expand.png
├── data/                      # Local data (if not using Drive)
├── ares_scraper_nobara.py    # Main script
├── config.json               # Your config (don't commit!)
├── config.example.json       # Template (commit this)
├── requirements.txt          # Dependencies
├── setup.sh                  # Setup script
└── .gitignore               # Git ignore file
```

---

## 🔧 Common Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run scraper
python ares_scraper_nobara.py

# View logs
tail -f logs/scraper_$(date +%Y%m%d).log

# Check if Google Drive is mounted
ls ~/GoogleDrive/

# Remount Google Drive
fusermount -u ~/GoogleDrive
rclone mount gdrive: ~/GoogleDrive --daemon

# Update dependencies
pip install --upgrade -r requirements.txt
```

---

## 🐛 Troubleshooting

### **Problem: "playwright: command not found"**

```bash
source venv/bin/activate  # Make sure venv is active!
pip install playwright
playwright install chromium
```

### **Problem: "Browser failed to launch"**

```bash
playwright install-deps chromium
```

### **Problem: "config.json not found"**

```bash
cp config.example.json config.json
nano config.json  # Edit with your details
```

### **Problem: "Permission denied" on Google Drive**

```bash
# Check if mounted
mount | grep GoogleDrive

# Remount
fusermount -u ~/GoogleDrive
rclone mount gdrive: ~/GoogleDrive --daemon
```

---

## 💡 Tips

### **Run in Background:**

```bash
nohup python ares_scraper_nobara.py > logs/run.log 2>&1 &
```

### **Schedule Daily Runs:**

```bash
# Edit crontab
crontab -e

# Add (runs daily at 9 AM):
0 9 * * * cd ~/projects/ares-scraper && ~/projects/ares-scraper/venv/bin/python ares_scraper_nobara.py
```

### **Debug Mode (see what's happening):**

```bash
# Run with Playwright inspector
PWDEBUG=1 python ares_scraper_nobara.py
```

### **Update config without editing file:**

```python
# Create .env file instead
cat > .env << 'EOF'
GOOGLE_EMAIL=miro.gonda@frostdesigngroup.com
GOOGLE_PASSWORD=your_password
EOF

# Then modify script to use:
from dotenv import load_dotenv
import os
load_dotenv()
```

---

## 📊 Example Output

```
2026-02-17 10:30:15 - INFO - ============================================================
2026-02-17 10:30:15 - INFO - 🦞 ARES SCRAPER - LOCAL VERSION
2026-02-17 10:30:15 - INFO - ============================================================
2026-02-17 10:30:15 - INFO - Target: GCash: UI Staff Augmentation 2024-2026
2026-02-17 10:30:15 - INFO - Headless: False
2026-02-17 10:30:15 - INFO - ============================================================
2026-02-17 10:30:16 - INFO - Launching browser...
2026-02-17 10:30:18 - INFO - ✓ Loaded cookies from: /home/miro/GoogleDrive/My Drive/.ares_cookies.json
2026-02-17 10:30:18 - INFO - Navigating to ARES...
2026-02-17 10:30:21 - INFO - Already logged in!
2026-02-17 10:30:22 - INFO - Listing all visible projects...
2026-02-17 10:30:24 - INFO -   • GCash: UI Staff Augmentation 2024-2026
2026-02-17 10:30:24 - INFO - Searching for project: GCash: UI Staff Augmentation 2024-2026
2026-02-17 10:30:26 - INFO - ✓ Found (exact match)
2026-02-17 10:30:26 - INFO - Expanding project...
2026-02-17 10:30:29 - INFO - ✓ Project expanded
2026-02-17 10:30:29 - INFO - Screenshot saved: logs/after_expand.png
2026-02-17 10:30:29 - INFO - Extracting PROCESS CARDS data...
2026-02-17 10:30:31 - INFO - ✓ PROCESS CARDS section found
2026-02-17 10:30:31 - INFO - ✓ ACTIVE count: 22
2026-02-17 10:30:31 - INFO - ============================================================
2026-02-17 10:30:31 - INFO - ✅ SUCCESS!
2026-02-17 10:30:31 - INFO - ============================================================
2026-02-17 10:30:31 - INFO - Process Cards ACTIVE: 22
2026-02-17 10:30:31 - INFO - ============================================================
2026-02-17 10:30:31 - INFO - ✓ Data saved to: /home/miro/GoogleDrive/My Drive/ARES_Data/ares_data_20260217_103031.json

🎉 Success! Active count: 22
Data saved to: /home/miro/GoogleDrive/My Drive/ARES_Data
```

---

## 🎉 You're Done!

**What you have now:**
- ✅ Professional Python environment
- ✅ Automated web scraper
- ✅ Google Drive integration
- ✅ Cookie persistence (skip login!)
- ✅ Detailed logging
- ✅ Production-ready code

**Next steps:**
1. Test with your real credentials
2. Solve CAPTCHA once
3. Enjoy automated runs!

**Need more help?** Check `NOBARA_SETUP_GUIDE.md` for full documentation.

---

## 📚 Files Included

1. **ares_scraper_nobara.py** - Main scraper (sync API, production-ready)
2. **config.example.json** - Configuration template
3. **requirements.txt** - Python dependencies
4. **setup.sh** - Automated setup script
5. **NOBARA_SETUP_GUIDE.md** - Complete documentation (15 parts!)

**Happy scraping!** 🚀
