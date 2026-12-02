"""Delete a listing and its audit while reserving their IDs."""
from .database import connect
from .security import event


def listing_for_deletion(db, listing_id):
    return db.execute("""SELECT l.id, l.mls_number, l.address, l.bridge_listing_id,
                a.id AS audit_id, a.email_status, a.failure_email_status
            FROM listings l LEFT JOIN audits a ON a.listing_id=l.id
            WHERE l.id=? AND listing_allowed(l.originating_system_name,l.agent_mls_id,l.agent_membership_class)""",
        (listing_id,)).fetchone()


def delete_listing(config, listing_id, confirmation):
    with connect(config.database_path) as db:
        if not db.in_transaction:
            db.execute("BEGIN IMMEDIATE")
        listing = listing_for_deletion(db, listing_id)
        if listing is None:
            raise LookupError("Listing not found.")
        if not confirmation or confirmation.strip() != listing["mls_number"]:
            raise ValueError("Enter the listing’s exact MLS number to confirm deletion.")
        if "email_sending" in (listing["email_status"], listing["failure_email_status"]):
            raise ValueError("An email is being sent for this audit. Wait for delivery to finish and try again.")

        audit_id = listing["audit_id"]
        db.execute("INSERT INTO deleted_listings(listing_id,audit_id,bridge_listing_id) VALUES(?,?,?)",
                   (listing_id, audit_id, listing["bridge_listing_id"]))
        if audit_id is not None:
            db.execute("DELETE FROM email_attempts WHERE audit_id=?", (audit_id,))
            db.execute("DELETE FROM failure_email_attempts WHERE audit_id=?", (audit_id,))
            db.execute("DELETE FROM audits WHERE id=?", (audit_id,))
        db.execute("DELETE FROM listings WHERE id=?", (listing_id,))
        detail = f"Deleted listing record {listing_id}"
        if audit_id is not None:
            detail += f" and audit {audit_id}"
        event(db, "listing.deleted", listing["mls_number"], detail)
        db.commit()
        return listing["mls_number"]
