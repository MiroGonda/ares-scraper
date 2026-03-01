#!/bin/bash

# ARES Scraper - Automated Setup for Nobara Linux
# Run this once to set up everything

echo "=================================="
echo "🚀 ARES Scraper Setup"
echo "=================================="
echo ""

# Check if running from project directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: requirements.txt not found"
    echo "Please run this script from the project directory"
    exit 1
fi

# Step 1: Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs data .vscode
echo "✓ Directories created"
echo ""

# Step 2: Create virtual environment
echo "🐍 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Step 3: Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Step 4: Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip --quiet
echo "✓ pip upgraded"
echo ""

# Step 5: Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt --quiet
echo "✓ Python dependencies installed"
echo ""

# Step 6: Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium
echo "✓ Chromium installed"
echo ""

# Step 7: Install Playwright system dependencies
echo "🔧 Installing Playwright system dependencies..."
echo "This requires sudo and may take a few minutes..."
sudo -v  # Prompt for password upfront
playwright install-deps chromium
echo "✓ System dependencies installed"
echo ""

# Step 8: Setup config file
echo "⚙️  Setting up configuration..."
if [ ! -f "config.json" ]; then
    cp config.example.json config.json
    echo "✓ config.json created from example"
    echo "⚠️  IMPORTANT: Edit config.json with your credentials!"
else
    echo "✓ config.json already exists"
fi
echo ""

# Step 9: Setup Google Drive (optional)
echo "💾 Google Drive Setup"
echo "Do you want to set up Google Drive access? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "Installing rclone..."
    if ! command -v rclone &> /dev/null; then
        sudo dnf install rclone -y
    fi
    
    echo "Creating mount point..."
    mkdir -p ~/GoogleDrive
    
    echo ""
    echo "Run 'rclone config' to set up Google Drive"
    echo "Then run: rclone mount gdrive: ~/GoogleDrive --daemon"
    echo ""
else
    echo "Skipping Google Drive setup"
    echo "You can set it up later with: sudo dnf install rclone"
fi
echo ""

# Step 10: Create .gitignore
echo "📝 Creating .gitignore..."
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
venv/
*.log

# Secrets
config.json
.env
*cookies*.json

# IDE
.vscode/
.idea/

# Output
data/
logs/

# OS
.DS_Store
EOF
echo "✓ .gitignore created"
echo ""

# Step 11: Verify installation
echo "🔍 Verifying installation..."
echo ""

# Check Python
python_version=$(python --version 2>&1)
echo "  Python: $python_version"

# Check Playwright
if python -c "from playwright.sync_api import sync_playwright" 2>/dev/null; then
    echo "  Playwright: ✓ Installed"
else
    echo "  Playwright: ✗ Not working"
fi

# Check pandas
if python -c "import pandas" 2>/dev/null; then
    echo "  Pandas: ✓ Installed"
else
    echo "  Pandas: ✗ Not working"
fi

echo ""

# Final instructions
echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit config.json with your credentials:"
echo "   nano config.json"
echo ""
echo "2. (Optional) Set up Google Drive:"
echo "   rclone config"
echo "   rclone mount gdrive: ~/GoogleDrive --daemon"
echo ""
echo "3. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "4. Run the scraper:"
echo "   python ares_scraper_nobara.py"
echo ""
echo "=================================="
