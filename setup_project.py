"""One-shot setup: python setup_project.py

Creates the database tables, loads the starter data and (optionally) the admin account.
Run it once after `pip install -r requirements.txt`.
"""
import subprocess
import sys

APPS = ["core", "catalog", "locations", "dossiers", "accounts"]


def run(*args):
    print("\n$ python manage.py " + " ".join(args))
    subprocess.check_call([sys.executable, "manage.py", *args])


if __name__ == "__main__":
    run("makemigrations", *APPS)  # app names are required the first time
    run("migrate")
    run("seed_demo")
    answer = input("\nCreate the admin account now? [Y/n] ").strip().lower()
    if answer in ("", "y", "yes"):
        run("createsuperuser")
    print("\nDone. Start the site with:  python manage.py runserver")
    print("Site: http://127.0.0.1:8000/   Admin: http://127.0.0.1:8000/admin/   Dashboard: http://127.0.0.1:8000/dashboard/")
