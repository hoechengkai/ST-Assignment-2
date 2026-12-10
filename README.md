# Software Testing Assignment 2

## Group Members

- Cheng Kai
- Vidar Pellving
- Ang Ke Jin

## Setup

### macOS/Linux

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows PowerShell

```bash
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running Tests

```bash
pytest
```

Run one task folder (`task1/`, `task2/`, `task3/` or `task4/`):

```bash
pytest task1/
```

```bash
pytest task4/ > task4/report.txt
```
