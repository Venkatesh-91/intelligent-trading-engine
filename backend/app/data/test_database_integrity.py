import sqlite3


def test_duplicate_protection():

    conn = sqlite3.connect("trading_engine.db")

    try:
        # Fetch an existing market record
        record = conn.execute("""
            SELECT symbol, timestamp, open, high, low, close, volume
            FROM market_data
            LIMIT 1
        """).fetchone()

        if record is None:
            print("No existing records found.")
            return

        try:
            # Attempt to insert the same record again
            conn.execute("""
                INSERT INTO market_data
                (symbol, timestamp, open, high, low, close, volume)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, record)

            conn.commit()

            print("ERROR: Duplicate record was accepted.")

        except sqlite3.IntegrityError:
            conn.rollback()

            print("SUCCESS: Duplicate record rejected!")
            print("Database integrity protection is working.")

    finally:
        conn.close()


if __name__ == "__main__":
    test_duplicate_protection()