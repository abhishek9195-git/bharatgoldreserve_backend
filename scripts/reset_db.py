import glob
import os
import subprocess
import sys

def run_command(command, shell=True):
    """Executes a command and exits if it fails."""
    print(f"🚀 Running: {command}")
    result = subprocess.run(command, shell=shell)
    if result.returncode != 0:
        print(f"❌ Error: Command failed with exit code {result.returncode}")
        sys.exit(result.returncode)

def main():
    # 1. Delete all existing migration scripts in migrations/versions/
    migration_files = glob.glob("migrations/versions/*.py")
    if migration_files:
        print(f"🧹 Cleaning up {len(migration_files)} old migration file(s)...")
        for file_path in migration_files:
            try:
                os.remove(file_path)
                print(f"   Deleted: {file_path}")
            except OSError as e:
                print(f"   Error deleting {file_path}: {e}")
    else:
        print("🧹 No existing migration files found to delete.")

    # 2. Reset Alembic version state in DB
    run_command("alembic stamp base")

    # 3. Generate brand new migration revision
    run_command('alembic revision --autogenerate -m "Updates"')

    # 4. Apply migration to head
    run_command("alembic upgrade head")

    # 5. Start Uvicorn dev server
    print("\n🎉 Setup complete! Starting Uvicorn server...\n")
    run_command("uvicorn app.main:app --reload")

if __name__ == "__main__":
    main()