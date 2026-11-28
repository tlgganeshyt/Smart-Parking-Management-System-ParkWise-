"""
ParkSense AI - Database Inspector CLI
Displays tables, schemas, and live records from PostgreSQL or SQLite.
"""
import os
import sys
from pathlib import Path

def get_env_database_url() -> str | None:
    # Check .env in backend
    env_paths = [
        Path("ParkSense-AI/backend/.env"),
        Path("backend/.env"),
        Path(__file__).resolve().parent.parent / "backend" / ".env",
    ]
    for ep in env_paths:
        if ep.exists():
            with open(ep, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("DATABASE_URL="):
                        val = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if val:
                            return val
    return os.environ.get("DATABASE_URL")

def show_database():
    db_url = get_env_database_url()
    
    # Check if PostgreSQL
    if db_url and ("postgresql" in db_url or "postgres" in db_url):
        show_postgresql(db_url)
    else:
        show_sqlite()

def show_postgresql(db_url: str):
    import psycopg
    # Convert postgresql+psycopg:// to standard connection string or URI
    clean_url = db_url.replace("+psycopg", "").replace("+asyncpg", "")
    print("=" * 80)
    print("PARKSENSE-AI / PARKWISE - POSTGRESQL DATABASE VIEWER")
    print(f"Connected to PostgreSQL: {clean_url.split('@')[-1] if '@' in clean_url else clean_url}")
    print("=" * 80)
    
    try:
        conn = psycopg.connect(clean_url)
        cur = conn.cursor()
        
        # Get public tables
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name;
        """)
        tables = [row[0] for row in cur.fetchall()]
        
        if not tables:
            print("No tables found in public schema.")
            return

        print(f"\nFound {len(tables)} PostgreSQL Database Tables:\n" + ", ".join(tables))
        print("-" * 80)

        for table in tables:
            cur.execute(f"""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = '{table}' 
                ORDER BY ordinal_position;
            """)
            columns = [c[0] for c in cur.fetchall()]
            
            cur.execute(f'SELECT COUNT(*) FROM "{table}";')
            count = cur.fetchone()[0]
            
            print(f"\n>>> TABLE: {table.upper()} (Total Records: {count})")
            print("Columns: " + ", ".join(columns))
            
            cur.execute(f'SELECT * FROM "{table}" LIMIT 10;')
            rows = cur.fetchall()
            
            if rows:
                header_str = " | ".join(str(c)[:18].ljust(18) for c in columns[:6])
                print("-" * len(header_str))
                print(header_str)
                print("-" * len(header_str))
                for row in rows:
                    row_str = " | ".join(str(v if v is not None else "NULL")[:18].ljust(18) for v in row[:6])
                    print(row_str)
                if count > 10:
                    print(f"... and {count - 10} more rows")
            else:
                print("  (Table is empty)")
            print()

        conn.close()
        print("=" * 80)
        print("Live PostgreSQL inspection complete.")
        print("You can also view these tables in pgAdmin 4 under Databases > smart_parking > Tables.")
        print("=" * 80)
    except Exception as e:
        print(f"Error querying PostgreSQL: {e}")
        print("Falling back to SQLite check...")
        show_sqlite()

def show_sqlite():
    import sqlite3
    candidates = [
        Path("smart_parking.db"),
        Path("ParkSense-AI/smart_parking.db"),
        Path(__file__).resolve().parent.parent / "smart_parking.db",
        Path(__file__).resolve().parent / "smart_parking.db",
    ]
    db_path = None
    for p in candidates:
        if p.exists():
            db_path = p.resolve()
            break
            
    if not db_path:
        print("Error: smart_parking.db not found.")
        sys.exit(1)
        
    print("=" * 80)
    print("PARKSENSE-AI / PARKWISE - SQLITE DATABASE VIEWER")
    print(f"Database File: {db_path}")
    print("=" * 80)
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [row[0] for row in cursor.fetchall()]
    
    if not tables:
        print("No user tables found in database.")
        return

    print(f"\nFound {len(tables)} Database Tables:\n" + ", ".join(tables))
    print("-" * 80)
    
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table});")
        columns = [col[1] for col in cursor.fetchall()]
        
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        count = cursor.fetchone()[0]
        
        print(f"\n>>> TABLE: {table.upper()} (Total Records: {count})")
        print("Columns: " + ", ".join(columns))
        
        cursor.execute(f"SELECT * FROM {table} LIMIT 10;")
        rows = cursor.fetchall()
        
        if rows:
            header_str = " | ".join(str(c)[:18].ljust(18) for c in columns[:6])
            print("-" * len(header_str))
            print(header_str)
            print("-" * len(header_str))
            for row in rows:
                row_str = " | ".join(str(v if v is not None else "NULL")[:18].ljust(18) for v in row[:6])
                print(row_str)
            if count > 10:
                print(f"... and {count - 10} more rows")
        else:
            print("  (Table is empty)")
        print()

    conn.close()

if __name__ == "__main__":
    show_database()
