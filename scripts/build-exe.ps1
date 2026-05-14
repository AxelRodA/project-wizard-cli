python -m pip install --upgrade pip
pip install pyinstaller
pyinstaller `
  --onefile `
  --name project-wizard `
  --add-data "wizard/templates;wizard/templates" `
  main.py
