## Running the project

Built with Python 3.14+. Rul all commands from repo root. 

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.init_db
python -m src.pokemon_team_maker.app
```

### Windows PowerShell
```powershell
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m scripts.init_db
python -m src.pokemon_team_maker.app
```

### Run tests from the virtual environment

```aiignore
python -m pytest tests/ct                  # component tests
python -m pytest tests/pw                  # browser tests
python -m pytest                           # everything
python -m pytest -v --headed               # everything verbose
```
