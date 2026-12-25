"""Create a synthetic factory database (no real company data)."""
import random, sqlite3
from datetime import datetime, timedelta

random.seed(42)
db = sqlite3.connect("factory.db")
db.executescript("""
DROP TABLE IF EXISTS devices; DROP TABLE IF EXISTS test_results; DROP TABLE IF EXISTS tickets;
CREATE TABLE devices(device_id INTEGER PRIMARY KEY, serial_no TEXT, factory TEXT, built_at TEXT);
CREATE TABLE test_results(test_id INTEGER PRIMARY KEY, device_id INTEGER, station TEXT, result TEXT, tested_at TEXT);
CREATE TABLE tickets(ticket_id INTEGER PRIMARY KEY, device_id INTEGER, priority TEXT, opened_at TEXT, resolved_at TEXT);
""")
start = datetime(2026, 1, 1)
stations = ["Battery", "Display", "Network", "Software"]
fmt = lambda d: d.strftime("%Y-%m-%d %H:%M:%S")

for i in range(1, 20001):
    factory = random.choice(["Factory_A", "Factory_B", "Factory_C"])
    built = start + timedelta(minutes=random.randint(0, 180 * 24 * 60))
    serial = f"SN{i:07d}"
    if i > 100 and random.random() < 0.004:          # planted duplicate serials
        serial = f"SN{random.randint(1, i - 1):07d}"
    db.execute("INSERT INTO devices VALUES(?,?,?,?)", (i, serial, factory, fmt(built)))
    failed = False
    for n, st in enumerate(stations):
        if random.random() < 0.003:                  # planted missing tests
            continue
        p = 0.02
        if factory == "Factory_B" and st == "Network": p = 0.09   # planted weak spot
        t = built + timedelta(hours=n + 1)
        res = "FAIL" if random.random() < p else "PASS"
        db.execute("INSERT INTO test_results(device_id,station,result,tested_at) VALUES(?,?,?,?)", (i, st, res, fmt(t)))
        if res == "FAIL":
            failed = True
            again = "FAIL" if random.random() < 0.15 else "PASS"
            db.execute("INSERT INTO test_results(device_id,station,result,tested_at) VALUES(?,?,?,?)", (i, st, again, fmt(t + timedelta(minutes=30))))
    if failed and random.random() < 0.6:
        pr = random.choices(["P1", "P2", "P3"], [1, 3, 6])[0]
        opened = built + timedelta(hours=6)
        hours = random.expovariate(1 / {"P1": 5, "P2": 16, "P3": 36}[pr])
        db.execute("INSERT INTO tickets(device_id,priority,opened_at,resolved_at) VALUES(?,?,?,?)", (i, pr, fmt(opened), fmt(opened + timedelta(hours=hours))))
db.commit()
