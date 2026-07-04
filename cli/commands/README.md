# CLI Commands

The CLI command router is implemented in `backend/cli/app.py` and exposed from:

```powershell
python app.py --help
python cli/app.py --help
```

Example commands:

```powershell
python app.py login --email ceo@technova.example --password demo
python app.py employee list
python app.py task list
python app.py finance summary
python app.py agent run finance
python app.py report generate --type company_performance
python app.py security overview
python app.py command ask "Why are sales down?"
```
