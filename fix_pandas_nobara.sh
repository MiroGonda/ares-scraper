#!/bin/bash

echo "🔧 Installing dependencies for pandas on Nobara Linux..."

# DNF5 syntax for development tools
echo "Installing development tools..."
sudo dnf install @development-tools -y

# Python dev headers
echo "Installing Python development headers..."
sudo dnf install python3-devel -y

# Numerical computing libraries
echo "Installing numerical libraries..."
sudo dnf install openblas-devel lapack-devel atlas-devel -y

# Additional build essentials
echo "Installing build essentials..."
sudo dnf install gcc gcc-c++ make cmake -y

# Activate virtual environment
source venv/bin/activate

# Clear pip cache and reinstall pandas
echo "📦 Installing pandas..."
pip cache purge
pip install --no-cache-dir --upgrade pip
pip install --no-cache-dir pandas

# Test installation
echo "✅ Testing pandas..."
python -c "import pandas as pd; print(f'Success! Pandas {pd.__version__} installed')"

echo "🎉 All done!"
