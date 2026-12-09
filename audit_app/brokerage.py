"""Brokerage identity and rolling audit allowances."""

from collections import Counter
from datetime import timedelta, timezone


def brokerage_key(office_id, name):
    """Group branches by MLS brokerage name, with an office ID fallback."""
    normalized_name = " ".join((name or "").split()).casefold()
    if normalized_name:
        return ("name", normalized_name)
    return ("office", (office_id or "").strip())


def remaining_audit_slots(db, now):
    """Count eligible listings and all saved selections in the last 30 days."""
    now = now.astimezone(timezone.utc)
    rows = db.execute("""
        WITH bounds(start, end) AS (VALUES (julianday(?), julianday(?))),
        activity AS (
            SELECT l.brokerage_id, l.brokerage_name,
                   julianday(l.first_processed_at) > bounds.start
                       AND julianday(l.first_processed_at) <= bounds.end AS new_listing,
                   a.id IS NOT NULL AS selected
            FROM listings l
            CROSS JOIN bounds
            LEFT JOIN audits a ON a.listing_id = l.id
                AND julianday(a.selected_at) > bounds.start
                AND julianday(a.selected_at) <= bounds.end
            WHERE listing_allowed(l.originating_system_name, l.agent_mls_id, l.agent_membership_class)
        )
        SELECT brokerage_id, brokerage_name, SUM(new_listing) AS listings, SUM(selected) AS audits
        FROM activity
        WHERE new_listing OR selected
        GROUP BY brokerage_id, brokerage_name
        """, ((now - timedelta(days=30)).isoformat(), now.isoformat()))
    listings = Counter()
    audits = Counter()
    for row in rows:
        key = brokerage_key(row["brokerage_id"], row["brokerage_name"])
        listings[key] += row["listings"]
        audits[key] += row["audits"]
    return {key: max(0, max(1, count // 20) - audits[key]) for key, count in listings.items()}
