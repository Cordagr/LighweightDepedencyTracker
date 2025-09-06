# Lightweight Dependency Tracker

A simple tool to analyze, report, and improve the health of your project's dependencies. Supports Python (`requirements.txt`) and Node.js (`package.json`).

## Features
- Detects outdated and vulnerable dependencies
- Suggests replacements and upgrades
- Generates an updated requirements file
- Beautiful terminal health summary (with visual bars)
- Flexible CLI options
- GitHub Actions CI/CD integration

## Quick Start
1. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   pip install rich
   ```
2. **Run the tool:**
   ```sh
   cd depcheck
   python main.py
   ```
   By default, analyzes the parent directory (where your `requirements.txt` or `package.json` lives).

## CLI Options
- `-p PATH`, `--path PATH`: Specify project directory
- `-i DEP1,DEP2`, `--ignore DEP1,DEP2`: Ignore specific dependencies
- `-d`, `--dev`: Include dev dependencies
- `-r FORMAT`, `--reporter FORMAT`: Output format (`plain`, `json`, `csv`, `xml`)
- `-v`, `--version`: Show version and exit

**Example:**
```sh
python main.py -p .. -r json -i requests,flask
```

## Output
- **Terminal Table:** Shows dependency status, vulnerabilities, and suggestions
- **Health Summary:** Visual bar chart of outdated/vulnerable dependencies
- **Updated File:** `requirements.updated.txt` with latest/suggested versions

## CI/CD Integration
A sample GitHub Actions workflow is provided in `.github/workflows/dependency-tracker.yml`.

## Supported Formats
- Python: `requirements.txt`
- Node.js: `package.json`

## Customization
- Add curated replacements in `analyze/replacements.py`
- Extend parsers for other ecosystems

## License
MIT

---
Made with [rich](https://github.com/Textualize/rich) for beautiful terminal output.
