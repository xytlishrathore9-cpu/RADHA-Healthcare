"""Create the database tables (and optionally demo data).

    python init_db.py             # tables + demo data (fictional accounts, clinics, articles)
    python init_db.py --no-demo   # tables only; creates an admin from ADMIN_EMAIL / ADMIN_PASSWORD in .env
    python init_db.py --reset     # DROP everything first, then recreate (destroys data!)
"""
import argparse

from app import create_app
from database.db import DEMO_PASSWORDS, ensure_admin_from_env, init_db, seed_demo_data


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialise the RADHA database.")
    parser.add_argument("--no-demo", action="store_true", help="do not insert demo data")
    parser.add_argument("--reset", action="store_true", help="drop all tables first")
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        init_db(reset=args.reset)
        print("Database tables created.")
        if args.no_demo:
            if ensure_admin_from_env():
                print("Admin account created from ADMIN_EMAIL / ADMIN_PASSWORD.")
            else:
                print("No admin created. Set ADMIN_EMAIL and ADMIN_PASSWORD in .env and run again.")
        elif seed_demo_data():
            print("Demo data added. Demo logins (fictional, for local use only):")
            print(f"  Admin:    admin@radha.example     / {DEMO_PASSWORDS['admin']}")
            print(f"  Provider: provider1@radha.example / {DEMO_PASSWORDS['provider']}")
            print(f"  Patient:  patient1@radha.example  / {DEMO_PASSWORDS['patient']}")
        else:
            print("Users already exist - demo data skipped.")


if __name__ == "__main__":
    main()
