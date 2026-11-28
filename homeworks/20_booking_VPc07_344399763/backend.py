from postgres_driver import transaction


def create_tables():
    with transaction() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                name TEXT NOT NULL CHECK (length(trim(name)) > 0)
            );
            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                number INTEGER UNIQUE NOT NULL CHECK (number > 0),
                seats INTEGER NOT NULL CHECK (seats > 0)
            );
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                table_id INTEGER NOT NULL REFERENCES tables(id),
                starts_at TIMESTAMP NOT NULL,
                ends_at TIMESTAMP NOT NULL CHECK (ends_at > starts_at)
            );
            CREATE INDEX IF NOT EXISTS bookings_table_time
                ON bookings(table_id, starts_at, ends_at);
        """)


def create_user(user):
    with transaction() as cur:
        cur.execute("INSERT INTO users (name) VALUES (%s) RETURNING id", (user.name,))
        return cur.fetchone()[0]


def create_table(table):
    with transaction() as cur:
        cur.execute("INSERT INTO tables (number, seats) VALUES (%s, %s) RETURNING id",
                    (table.number, table.seats))
        return cur.fetchone()[0]


def _is_available(cur, booking, lock=False):
    query = "SELECT id FROM tables WHERE id = %s"
    cur.execute(query + (" FOR UPDATE" if lock else ""), (booking.table_id,))
    if cur.fetchone() is None:
        raise ValueError("Стол не найден")
    cur.execute("""SELECT 1 FROM bookings
        WHERE table_id = %s AND starts_at < %s AND ends_at > %s LIMIT 1""",
                (booking.table_id, booking.ends_at, booking.starts_at))
    return cur.fetchone() is None


def check_table_availability(booking):
    with transaction() as cur:
        return _is_available(cur, booking)


def create_booking(booking):
    with transaction() as cur:
        if not _is_available(cur, booking, lock=True):
            raise ValueError("Стол уже занят в это время")
        cur.execute("""INSERT INTO bookings (user_id, table_id, starts_at, ends_at)
            VALUES (%s, %s, %s, %s) RETURNING id""",
                    (booking.user_id, booking.table_id, booking.starts_at, booking.ends_at))
        return cur.fetchone()[0]


def get_all_bookings():
    with transaction() as cur:
        cur.execute("""SELECT b.id, u.name, t.number, b.starts_at, b.ends_at
            FROM bookings b JOIN users u ON u.id=b.user_id
            JOIN tables t ON t.id=b.table_id ORDER BY b.starts_at, b.id""")
        return cur.fetchall()
