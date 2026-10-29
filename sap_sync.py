"""Background push of attendance to SAP. SAP already defaults every booked student to Present, so the only
thing we ever send is who was Absent -- Present and Late marks are just recorded as "nothing to do" and
skipped, with no network call. Every Absent goes out within SYNC_SECONDS, with no teacher action."""
import sqlite3
import threading
import time

import sap_adapter
from config import DB, SESSION_MINUTES, SYNC_SECONDS


def sync_sap():
    """Close expired QR sessions, then send every waiting Absent mark to SAP (Present/Late marks need no
    SAP action, so they're just marked done). A record SAP refuses is set aside (sent=2) so one bad
    student never blocks the rest. A SAP outage stops the run and retries next cycle."""
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    try:
        c.execute("UPDATE sessions SET open=0 WHERE open=1 AND started < ?", (time.time() - SESSION_MINUTES * 60,))
        c.execute("UPDATE marks SET sent=1 WHERE sent=0 AND status IN ('present','late')")
        c.commit()
        if sap_adapter.MODE != "odata":
            return 0
        rows = c.execute("""SELECT m.session_id, m.roll, m.ts, m.status, s.course, s.started, e.module_code, e.event_name FROM marks m
                            JOIN sessions s ON s.id=m.session_id LEFT JOIN events e ON e.id=s.event_id
                            WHERE m.sent=0 AND m.status='absent' ORDER BY m.ts""").fetchall()
        done = 0
        for r in rows:
            rec = {"roll": r["roll"], "ts": r["ts"], "status": r["status"], "module": r["module_code"],
                   "event": r["event_name"], "class_start": r["started"]}
            ok, msg, bad_record = sap_adapter.push_attendance(r["course"], r["session_id"], [rec])
            if ok:
                c.execute("UPDATE marks SET sent=1 WHERE session_id=? AND roll=?", (r["session_id"], r["roll"]))
                done += 1
            elif bad_record:
                c.execute("UPDATE marks SET sent=2, sap_note=? WHERE session_id=? AND roll=?", (msg, r["session_id"], r["roll"]))
            else:
                print("SAP sync stopped:", msg)  # SAP down or login problem: retry next cycle
                break
            c.commit()
        return done
    finally:
        c.close()


def sync_loop():
    while True:
        time.sleep(SYNC_SECONDS)
        try:
            sync_sap()
        except Exception as e:  # keep the loop alive whatever happens
            print("SAP sync error:", e)


def start_sync():
    threading.Thread(target=sync_loop, daemon=True).start()  # run gunicorn with --workers 1