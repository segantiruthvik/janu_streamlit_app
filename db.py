import sqlite3
from typing import Iterable

DB_PATH = "app.db"

def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        brand TEXT,
        description TEXT,
        price REAL NOT NULL CHECK(price >= 0),
        quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
        image_url TEXT,
        display_rank INTEGER NOT NULL DEFAULT 1000,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()

def list_products_instock(search_text=""):
    conn = get_db()
    like = f"%{search_text.strip()}%"
    q = """
      SELECT * FROM products
      WHERE quantity > 0
        AND (name LIKE ? OR ifnull(brand,'') LIKE ? OR ifnull(description,'') LIKE ?)
      ORDER BY display_rank ASC, name ASC
    """
    return conn.execute(q, (like, like, like)).fetchall()

def list_products_all():
    conn = get_db()
    return conn.execute("SELECT * FROM products ORDER BY display_rank ASC, name ASC").fetchall()

def get_product(pid: int):
    conn = get_db()
    return conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()

def upsert_product(data: dict):
    conn = get_db()
    if data.get("id"):
        conn.execute("""
            UPDATE products
               SET name=?, brand=?, description=?, price=?, quantity=?, image_url=?, display_rank=?, updated_at=CURRENT_TIMESTAMP
             WHERE id=?
        """, (data["name"], data.get("brand"), data.get("description"), data["price"], data["quantity"],
              data.get("image_url"), data["display_rank"], data["id"]))
    else:
        conn.execute("""
            INSERT INTO products (name, brand, description, price, quantity, image_url, display_rank)
            VALUES (?,?,?,?,?,?,?)
        """, (data["name"], data.get("brand"), data.get("description"), data["price"], data["quantity"],
              data.get("image_url"), data["display_rank"]))
    conn.commit()

def bulk_insert(rows: Iterable[tuple]):
    conn = get_db()
    conn.executemany("""
        INSERT INTO products (name, brand, description, price, quantity, image_url, display_rank)
        VALUES (?,?,?,?,?,?,?)
    """, rows)
    conn.commit()

def delete_product(pid: int):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id=?", (pid,))
    conn.commit()

def reseed_ranks(gap=10):
    conn = get_db()
    rows = conn.execute("SELECT id FROM products ORDER BY display_rank ASC, name ASC").fetchall()
    rank = gap
    for r in rows:
        conn.execute("UPDATE products SET display_rank=? WHERE id=?", (rank, r["id"]))
        rank += gap
    conn.commit()
