"""Disposable PR-preview fixtures; all delivery records are simulated."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from .database import connect
from .job import LISTING_COLUMNS, run_job
from .simulation import DemoReso, _listing


def _cap_listing(number, entered):
    office = (number - 1) % 2 + 1
    return {
        **_listing(f"DEMO-CAP-{number:02}", f"cap-office-{office}", f"cap-broker-{office}", entered),
        "brokerage_name": "Demo Cap Realty",
        "brokerage_address": f"10 Example Avenue, Suite {office}, Toronto ON",
    }


def _seed_cap_scenario(config, now):
    """Recreate six selections made before the cap and run the next draw."""
    marks = ",".join("?" for _ in LISTING_COLUMNS)
    with connect(config.database_path) as db:
        for number in range(1, 27):
            processed_at = now - timedelta(days=(27, 20, 13, 6)[(number - 1) // 2 % 4])
            row = _cap_listing(number, processed_at - timedelta(hours=1))
            historical_selection = number in (1, 2, 3, 4, 5, 7)
            timestamp = processed_at.isoformat(timespec="seconds")
            row.update(bridge_listing_id=row["listing_id"], first_processed_at=timestamp,
                       processing_status="email_sent" if historical_selection else "processed_not_selected")
            listing_id = db.execute(f"INSERT INTO listings({','.join(LISTING_COLUMNS)}) VALUES({marks})",
                                    tuple(row.get(key) for key in LISTING_COLUMNS)).lastrowid
            if historical_selection:
                db.execute("""
                    INSERT INTO audits(listing_id, selected_at, brokerage_id, brokerage_name, broker_id,
                                       broker_name, agent_name, intended_to, intended_cc, actual_recipients,
                                       test_mode, email_status, email_sent_at, outcome, outcome_at, selection_metadata)
                    VALUES(?, ?, ?, ?, ?, ?, ?, '[]', '[]', '[]', 1, 'email_sent', ?, 'passed', ?, '{}')
                    """, (listing_id, timestamp, row["brokerage_id"], row["brokerage_name"],
                          row["broker_id"], row["broker_name"], row["agent_name"], timestamp, timestamp))
        db.commit()

    # Both cooldowns have expired. A 100% draw targets the new listing so the
    # brokerage's exhausted allowance is the rule that blocks it.
    demo = replace(config, env="test", email_enabled=False, rate=1,
                   brokerage_cooldown_days=5, broker_cooldown_days=3)
    candidate = _cap_listing(27, now - timedelta(minutes=1))
    run_job(demo, client=DemoReso([candidate]), now=now)


def seed_development(config):
    now = datetime.now(timezone.utc)
    rows = [_listing(f"DEMO-{number}", f"office-{number}", f"broker-{number}",
                     now - timedelta(hours=number)) for number in range(1, 5)]
    # The regular workflow builds fixture records with a local stub. This config
    # never leaves this function and has no credentials or live intake client.
    demo = replace(config, env="test", email_enabled=True, rate=1)
    run_job(demo, client=DemoReso(rows), now=now - timedelta(seconds=1), sender=lambda *args: "SIMULATED-NOT-SENT")
    with connect(config.database_path) as db:
        # Demonstrate distinct response states without touching live integrations.
        actual_now = datetime.now(timezone.utc)
        for audit_id, elapsed in ((1, 26), (2, 22), (3, 10)):
            sent = actual_now - timedelta(hours=elapsed)
            db.execute("UPDATE audits SET email_status='email_sent',email_sent_at=?,response_due_at=? WHERE id=?",
                       (sent.isoformat(), (sent + timedelta(hours=24)).isoformat(), audit_id))
            db.execute("UPDATE listings SET processing_status='email_sent' WHERE id=(SELECT listing_id FROM audits WHERE id=?)", (audit_id,))
        db.execute('UPDATE audits SET response_received_at=? WHERE id=3', ((actual_now-timedelta(hours=2)).isoformat(),))
        db.execute("UPDATE audits SET email_status='email_pending',email_sent_at=NULL,response_due_at=NULL WHERE id=4")
        db.execute("UPDATE listings SET processing_status='email_pending' WHERE id=(SELECT listing_id FROM audits WHERE id=4)")
        db.execute("INSERT INTO app_users(email,display_name,role) VALUES(?,?,?)",
                   ("reviewer@example.invalid", "Demo Reviewer", "reviewer"))
        db.commit()
    _seed_cap_scenario(config, now)
