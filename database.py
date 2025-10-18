"""
database.py
Full DB module for TBMS (Truck Billing Management System)
"""
import sqlite3
import os
import logging
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime

DEFAULT_DB_PATH = "tbms.db"
LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "app.log")

os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

CREATE_TABLE_BILLS = """
CREATE TABLE IF NOT EXISTS bills (
    bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_date DATE NOT NULL,
    company_name TEXT NOT NULL,
    total_freight REAL NOT NULL DEFAULT 0.00,
    total_tax REAL NOT NULL DEFAULT 0.00,
    total_amount REAL NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by TEXT DEFAULT 'admin',
    status TEXT DEFAULT 'active' CHECK(status IN ('active', 'cancelled', 'revised'))
);
"""

CREATE_TABLE_BILL_ITEMS = """
CREATE TABLE IF NOT EXISTS bill_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id INTEGER NOT NULL,
    serial_no INTEGER NOT NULL,
    entry_date DATE NOT NULL,
    truck_no TEXT NOT NULL,
    dc_no TEXT NOT NULL,
    location TEXT NOT NULL,
    item_name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    weight REAL NOT NULL CHECK(weight > 0),
    rate REAL NOT NULL CHECK(rate > 0),
    freight REAL NOT NULL,
    srb_tax REAL NOT NULL,
    total REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id) ON DELETE CASCADE
);
"""

CREATE_TABLE_APP_SETTINGS = """
CREATE TABLE IF NOT EXISTS app_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_INDEXES_SQL = [
    "CREATE INDEX IF NOT EXISTS idx_bills_date ON bills(bill_date);",
    "CREATE INDEX IF NOT EXISTS idx_bills_company ON bills(company_name);",
    "CREATE INDEX IF NOT EXISTS idx_items_bill ON bill_items(bill_id);",
    "CREATE INDEX IF NOT EXISTS idx_items_truck ON bill_items(truck_no);",
    "CREATE INDEX IF NOT EXISTS idx_items_date ON bill_items(entry_date);",
]

DEFAULT_SETTINGS = {
    "tax_rate": "0.15",
    "company_name": "Haseeb & Sajawal Enterprises",
    "logo_path": "logo.png",
}

def get_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=30, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    try:
        conn = get_connection(db_path)
        cur = conn.cursor()
        cur.executescript(CREATE_TABLE_BILLS + CREATE_TABLE_BILL_ITEMS + CREATE_TABLE_APP_SETTINGS)
        for idx_sql in CREATE_INDEXES_SQL:
            cur.execute(idx_sql)
        for k, v in DEFAULT_SETTINGS.items():
            cur.execute(
                "INSERT OR IGNORE INTO app_settings (setting_key, setting_value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP);",
                (k, v),
            )
        conn.commit()
        logging.info("Database initialized at %s", db_path)
    except Exception as e:
        logging.exception("Failed to initialize database: %s", e)
        raise
    finally:
        conn.close()

def get_setting(conn: sqlite3.Connection, key: str) -> Optional[str]:
    cur = conn.execute("SELECT setting_value FROM app_settings WHERE setting_key = ?", (key,))
    row = cur.fetchone()
    return row["setting_value"] if row else None

def set_setting(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        """
        INSERT INTO app_settings (setting_key, setting_value, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(setting_key) DO UPDATE SET
            setting_value = excluded.setting_value,
            updated_at = excluded.updated_at;
        """,
        (key, value),
    )

def save_bill(conn: sqlite3.Connection, bill_data: Dict[str, Any], items: List[Dict[str, Any]]) -> int:
    try:
        cur = conn.cursor()
        cur.execute("BEGIN;")
        cur.execute(
            """
            INSERT INTO bills (bill_date, company_name, total_freight, total_tax, total_amount, created_by)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (
                bill_data["bill_date"],
                bill_data["company_name"],
                round(float(bill_data.get("total_freight", 0.0)), 2),
                round(float(bill_data.get("total_tax", 0.0)), 2),
                round(float(bill_data.get("total_amount", 0.0)), 2),
                bill_data.get("created_by", "admin"),
            ),
        )
        bill_id = cur.lastrowid

        insert_item_sql = """
            INSERT INTO bill_items (
                bill_id, serial_no, entry_date, truck_no, dc_no, location, item_name,
                quantity, weight, rate, freight, srb_tax, total
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """

        for item in items:
            cur.execute(
                insert_item_sql,
                (
                    bill_id,
                    int(item["serial_no"]),
                    item["entry_date"],
                    item["truck_no"],
                    item["dc_no"],
                    item["location"],
                    item["item_name"],
                    int(item["quantity"]),
                    round(float(item["weight"]), 2),
                    round(float(item["rate"]), 2),
                    round(float(item["freight"]), 2),
                    round(float(item["srb_tax"]), 2),
                    round(float(item["total"]), 2),
                ),
            )

        conn.commit()
        logging.info("Saved bill_id=%d with %d items", bill_id, len(items))
        return bill_id
    except Exception as e:
        conn.rollback()
        logging.exception("Failed to save bill: %s", e)
        raise

def get_bill(conn: sqlite3.Connection, bill_id: int) -> Optional[Dict[str, Any]]:
    cur = conn.cursor()
    cur.execute("SELECT * FROM bills WHERE bill_id = ?", (bill_id,))
    header = cur.fetchone()
    if not header:
        return None

    cur.execute("SELECT * FROM bill_items WHERE bill_id = ? ORDER BY serial_no ASC", (bill_id,))
    items_rows = cur.fetchall()

    bill = dict(header)
    items = [dict(row) for row in items_rows]
    return {"bill": bill, "items": items}

def delete_bill(conn, bill_id):
    """Delete a bill and its items from the database."""
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM bill_items WHERE bill_id = ?", (bill_id,))
        cursor.execute("DELETE FROM bills WHERE bill_id = ?", (bill_id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e


def search_bills(
    conn: sqlite3.Connection,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    company: Optional[str] = None,
    truck_no: Optional[str] = None,
    dc_no: Optional[str] = None,
    limit: int = 200,
    offset: int = 0,
) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM bills WHERE 1=1"
    params: List[Any] = []

    if date_from:
        sql += " AND bill_date >= ?"
        params.append(date_from)
    if date_to:
        sql += " AND bill_date <= ?"
        params.append(date_to)
    if company:
        sql += " AND company_name LIKE ?"
        params.append(f"%{company}%")
    # truck_no and dc_no filtering via join if provided
    if truck_no or dc_no:
        sql = """
            SELECT DISTINCT b.* FROM bills b
            JOIN bill_items i ON b.bill_id = i.bill_id
            WHERE 1=1
        """
        params = []
        if truck_no:
            sql += " AND i.truck_no LIKE ?"
            params.append(f"%{truck_no}%")
        if dc_no:
            sql += " AND i.dc_no LIKE ?"
            params.append(f"%{dc_no}%")
        if date_from:
            sql += " AND b.bill_date >= ?"
            params.append(date_from)
        if date_to:
            sql += " AND b.bill_date <= ?"
            params.append(date_to)
        if company:
            sql += " AND b.company_name LIKE ?"
            params.append(f"%{company}%")

    sql += " ORDER BY bill_date DESC, bill_id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    cur = conn.cursor()
    cur.execute(sql, tuple(params))
    rows = cur.fetchall()
    return [dict(r) for r in rows]

def get_bill_details(conn: sqlite3.Connection, bill_id: int) -> Optional[Dict[str, Any]]:
    """
    Fetch full bill details (header + items) for a given bill_id.
    """
    try:
        cur = conn.cursor()
        # Fetch bill header
        cur.execute("SELECT * FROM bills WHERE bill_id = ?", (bill_id,))
        bill_header = cur.fetchone()
        if not bill_header:
            return None

        # Fetch related items
        cur.execute("SELECT * FROM bill_items WHERE bill_id = ? ORDER BY serial_no ASC", (bill_id,))
        items_rows = cur.fetchall()

        return {
            "bill": dict(bill_header),
            "items": [dict(row) for row in items_rows]
        }
    except Exception as e:
        logging.exception("Error getting bill details: %s", e)
        raise


def parse_ddmmyyyy_to_iso(date_str: str):
    try:
        from datetime import datetime
        return datetime.strptime(date_str, "%d/%m/%Y").strftime("%Y-%m-%d")
    except Exception:
        return date_str


def delete_bill(conn, bill_id):
    """Delete a bill and its items from the database."""
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM bill_items WHERE bill_id = ?", (bill_id,))
        cursor.execute("DELETE FROM bills WHERE bill_id = ?", (bill_id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e

def calculate_item_values(quantity: int, weight: float, rate: float, tax_rate: float = 0.15) -> Tuple[float, float, float]:
    freight = round(rate * weight, 2)
    srb_tax = round((freight*0.15),2)
    total = round(freight + srb_tax,2)
    return freight, srb_tax, total

if __name__ == "__main__":
    init_db(DEFAULT_DB_PATH)
    conn = get_connection(DEFAULT_DB_PATH)
    try:
        tax_rate_str = get_setting(conn, "tax_rate") or "0.15"
        tax_rate = float(tax_rate_str)
        today_iso = datetime.now().strftime("%Y-%m-%d")
        items_sample = []
        qty1, wt1, rate1 = 2, 500.0, 1.5
        freight1, tax1, total1 = calculate_item_values(qty1, wt1, rate1, tax_rate)
        items_sample.append(
            {
                "serial_no": 1,
                "entry_date": today_iso,
                "truck_no": "ABC-123",
                "dc_no": "DC001",
                "location": "Karachi",
                "item_name": "Cement Bags",
                "quantity": qty1,
                "weight": wt1,
                "rate": rate1,
                "freight": freight1,
                "srb_tax": tax1,
                "total": total1,
            }
        )
        total_freight = freight1
        total_tax = tax1
        total_amount = total_freight + total_tax
        bill_header = {
            "bill_date": today_iso,
            "company_name": get_setting(conn, "company_name") or "Haseeb & Sajawal Enterprises",
            "total_freight": total_freight,
            "total_tax": total_tax,
            "total_amount": total_amount,
            "created_by": "demo_user",
        }
        bill_id = save_bill(conn, bill_header, items_sample)
        print(f"Inserted sample bill_id: {bill_id}")
    finally:
        conn.close()
