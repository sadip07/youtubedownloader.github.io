#!/bin/bash
# Test script for Facebook-Posts-Automation

echo "=== Testing Facebook-Posts-Automation ==="
echo ""

# Check Python version
echo "1. Checking Python version..."
python --version

# Check if dependencies are installed
echo ""
echo "2. Checking dependencies..."
python -c "import selenium; print('✓ selenium:', selenium.__version__)" 2>&1 || echo "✗ selenium not found"
python -c "import PyQt5; print('✓ pyqt5 installed')" 2>&1 || echo "✗ pyqt5 not found"
python -c "import sqlite3; print('✓ sqlite3 installed')" 2>&1 || echo "✗ sqlite3 not found"
python -c "import cryptography; print('✓ cryptography:', cryptography.__version__)" 2>&1 || echo "✗ cryptography not found"
python -c "import keyring; print('✓ keyring installed')" 2>&1 || echo "✗ keyring not found"

# Syntax check
echo ""
echo "3. Syntax checking Python files..."
python -m py_compile main.py && echo "✓ main.py syntax OK" || echo "✗ main.py has syntax errors"
python -m py_compile Bot.py && echo "✓ Bot.py syntax OK" || echo "✗ Bot.py has syntax errors"

# Import test
echo ""
echo "4. Testing imports..."
python -c "from main import *; print('✓ main.py imports OK')" 2>&1 || echo "✗ main.py import failed"
python -c "from Bot import FacebookBot; print('✓ Bot.py imports OK')" 2>&1 || echo "✗ Bot.py import failed"

# JSON validation
echo ""
echo "5. Validating sample_data.json..."
python -c "import json; json.load(open('sample_data.json')); print('✓ sample_data.json is valid JSON')" 2>&1 || echo "✗ sample_data.json is invalid"

# Database test
echo ""
echo "6. Testing database creation..."
python -c "
import sqlite3
conn = sqlite3.connect('test_db.db')
cursor = conn.cursor()
cursor.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)')
cursor.execute('CREATE TABLE posts (id INTEGER PRIMARY KEY, user_id INTEGER, message TEXT, media_path TEXT)')
cursor.execute('CREATE TABLE targets (id INTEGER PRIMARY KEY, user_id INTEGER, url TEXT)')
cursor.execute('CREATE TABLE tasks (id INTEGER PRIMARY KEY, user_id INTEGER, task_name TEXT, post_id INTEGER, date_time TEXT)')
conn.commit()
conn.close()
print('✓ Database tables created successfully')
" 2>&1 || echo "✗ Database test failed"

# Cleanup
rm -f test_db.db

echo ""
echo "=== All tests completed ==="
echo ""
echo "To run the application:"
echo "  python main.py"
echo ""
echo "Note: You need Mozilla GeckoDriver in the project directory or specify its path in Bot.py"
