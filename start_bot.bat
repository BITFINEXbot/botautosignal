@echo off
echo Стартиране на бота...
python -m pip install --upgrade pip
pip install -r requirements.txt
python bot.py
pause
