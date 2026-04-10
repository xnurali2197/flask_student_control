# Control Student (Flask)

This project is a simple Flask application for managing student records. It provides basic functionality to add, view, edit students and upload student photos.

## Overview
- Framework: Flask
- Language: Python
- Key directories: `templates/`, `static/uploads/`, and `instance/` for configuration

## Requirements
- Python 3.8+ (3.10 or 3.11 recommended)
- virtualenv or venv
- Flask

To install dependencies from a `requirements.txt` file, run:

```powershell
pip install -r requirements.txt
```

If there is no `requirements.txt`, install the minimum required package:

```powershell
pip install flask
```

## Running the project locally (Windows PowerShell)
1. Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install required packages:

```powershell
pip install -r requirements.txt
# or if requirements.txt is not present:
pip install flask
```

3. Run the Flask application:

```powershell
# Option A: using Flask CLI
$env:FLASK_APP = "app.py"
$env:FLASK_ENV = "development"
flask run

# Option B: run directly with Python
python app.py
```

The server usually runs at http://127.0.0.1:5000.

## Project structure
```
control_student/
├─ app.py                 # Flask application (entry point)
├─ instance/              # For sensitive config or DB files
├─ static/
│  └─ uploads/            # Uploaded images (student photos)
├─ templates/
│  ├─ base.html
│  ├─ index.html
│  ├─ student_add.html
│  ├─ student_detail.html
│  └─ student_update.html
```

## Important notes
- The `instance/` folder is intended for sensitive settings such as `config.py` or the SQLite DB file.
- Uploaded files and images are stored in `static/uploads/`. Add validation/sanitization for file uploads before deploying to production.
- If you use a database (SQLite or other), include migration and connection instructions in the README.

## Security and deployment
- Keep SECRET_KEY and other secrets in `instance/config.py` or environment variables.
- Set `FLASK_ENV=production` in production and run behind a production WSGI server such as gunicorn or uWSGI.

## Recommendations
- Create `requirements.txt`: `pip freeze > requirements.txt`
- Add unit tests (pytest) for better maintainability

## Contributing
- If you find bugs or want to improve the project, please open an issue or submit a pull request.

---

If you want additional sections (database schema, API endpoints, tests) added to the English README, tell me what to include and I'll update it.