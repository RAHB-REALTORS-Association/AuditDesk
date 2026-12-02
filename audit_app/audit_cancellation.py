"""Close an audit while retaining the listing and its history."""
from .database import connect
from .emailer import utcnow
from .security import event


def audit_for_cancellation(db, audit_id):
    return db.execute("""SELECT l.mls_number, l.address, a.email_status, a.failure_email_status
        FROM audits a JOIN listings l ON l.id=a.listing_id
        WHERE a.id=? AND a.cancelled_at IS NULL AND COALESCE(a.outcome,'')<>'passed'
        AND listing_allowed(l.originating_system_name,l.agent_mls_id,l.agent_membership_class)""",
        (audit_id,)).fetchone()


def cancel_audit(config, audit_id, confirmation):
    with connect(config.database_path) as db:
        if not db.in_transaction:
            db.execute("BEGIN IMMEDIATE")
        audit = audit_for_cancellation(db, audit_id)
        if audit is None:
            raise LookupError("Open audit not found.")
        if not confirmation or confirmation.strip() != audit["mls_number"]:
            raise ValueError("Enter the listing’s exact MLS number to confirm cancellation.")
        if "email_sending" in (audit["email_status"], audit["failure_email_status"]):
            raise ValueError("An email is being sent for this audit. Wait for delivery to finish and try again.")
        db.execute("UPDATE audits SET cancelled_at=? WHERE id=?", (utcnow(), audit_id))
        event(db, "audit.cancelled", audit_id, f"MLS {audit['mls_number']}")
        db.commit()
        return audit["mls_number"]
