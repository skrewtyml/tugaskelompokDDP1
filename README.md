## make sure jalanin ini dulu
    git clone <url-repo>
    cd <nama-folder>
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Tes: `python manage.py test`
Konvensi tim: lihat `docs/CONVENTIONS.md`.