@echo off
cd /d "E:\discord_chat_automation"
echo =================================================== >> automation.log
echo Start Time: %date% %time% >> automation.log
echo =================================================== >> automation.log
venv\Scripts\python.exe main.py >> automation.log 2>&1
echo =================================================== >> automation.log
echo End Time: %date% %time% >> automation.log
echo =================================================== >> automation.log
