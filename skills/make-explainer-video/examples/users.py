"""Call get_user twice and count the SELECTs that SQLite actually executes."""
from contextlib import closing
from functools import cache
import json
import sqlite3


def trace():
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)')
        db.execute("INSERT INTO users VALUES (42, 'Ada')")

        @cache
        def get_user(user_id):
            row = db.execute('SELECT name FROM users WHERE id = ?', (user_id,)).fetchone()
            return row[0] if row else None

        statements = []
        db.set_trace_callback(statements.append)
        calls = []
        for _ in range(2):
            hits = get_user.cache_info().hits
            name = get_user(42)
            calls.append({
                'call': 'get_user(42)',
                'result': name,
                'cache': 'hit' if get_user.cache_info().hits > hits else 'miss',
                'total_selects': sum(s.startswith('SELECT') for s in statements),
            })
        return calls


if __name__ == '__main__':
    print(json.dumps(trace(), indent=2))
