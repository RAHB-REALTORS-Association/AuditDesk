# Architecture and module boundaries

AuditDesk is a modular monolith: one Python process serves staff pages, runs the optional scheduler, and owns a SQLite database. The production image uses one Gunicorn worker with four threads. A service lock prevents overlapping processes from owning the same database; a separate job lock serializes intake and delivery work.

## Entry points and presentation

| Module | Responsibility |
| --- | --- |
| `main.py`, `audit_app/__main__.py` | Thin launchers for the same CLI |
| `audit_app/cli.py` | Parse commands, load `.env` without overriding the environment, configure JSON logging, invoke services |
| `audit_app/wsgi.py` | Create the deployment app and start its runtime under Gunicorn |
| `audit_app/application.py` | Flask app factory, identity/request guards, authorization, routes, mutation orchestration, exports, errors, and response headers |
| `audit_app/runtime.py` | Service lock, interrupted-work recovery, optional scheduler, local HTTP startup |
| `audit_app/web.py` | Page composition, navigation, tab capability map, history queries, and form revisions |
| `audit_app/lists.py` | Validated page sizes, parameterized filters, sorting, and shared list controls |
| `audit_app/views/common.py` | Escaping, local time, status badges, sort headings, recipients, and CSRF form tokens |
| `audit_app/views/workflow.py` | Audit result forms and failed-notice previews |
| `audit_app/views/management.py` | Selection settings, access management, and activity views |
| `audit_app/views/emails.py` | Email template editor and rendered previews |
| `audit_app/views/reports.py` | Daily and brokerage HTML reports |
| `audit_app/static/` | Shared styles, navigation/sorting/column/branch scripts, email editor script, and branding |

List filters and row counts are represented in URLs; column preferences are stored by table in browser storage. `lists.py` bounds SQL history queries to a validated page size, applies parameterized search/status filters, and maps sort labels to fixed fields. Reports page aggregate rows, keeping brokerage branches with their parent. Hiding columns and paging do not affect full exports. Bulk selections persist across pages in tab-scoped storage, keyed by authenticated identity, with a 200-audit limit.

The `audits` URL serves Audit queue: its source excludes passed outcomes before filtering, counting and pagination. Failed audits remain visible with Follow-up required work status. The `listings` URL serves Listing history, joining each considered listing to its audit when present, with a separate validated audit-outcome filter and links to the result page. Passing or remediating an audit changes no stored history or report scope; it only removes the result from the queue. No schema migration is needed.

Views format data and construct HTML. Routes authorize and validate HTTP input before calling workflow services. Visibility checks in navigation do not substitute for server-side permissions. `templates.py` handles email content and sanitization; it is separate from browser presentation in `views/`.

## Workflow and infrastructure

| Module | Responsibility |
| --- | --- |
| `config.py` | Environment parsing, immutable configuration, development isolation, web identity/origin validation |
| `database.py` | SQLite connections, schema initialization, transactions, record revisions, activity records |
| `security.py` | Signed Cloudflare Access assertions, application identities/roles/capabilities, CSRF, bootstrap access |
| `bridge.py` (`ResoClient`) | RESO Web API/OData metadata and listing/contact reads, field mapping, bounded transient retries |
| `job.py` | Active intake window, fair selection/cooldowns, duplicate prevention, request delivery and retries |
| `brokerage.py` | Brokerage grouping and rolling selection cap |
| `refresh.py` | Explicit bulk refresh of unsent audit listing/contact snapshots and recipients; bounded batches, job lock and conflict checks; no selection or delivery |
| `office_calendar.py`, `responses.py` | Managed weekly hours/holiday dates, send/deadline availability, independently recorded response receipt |
| `emailer.py` | Recipient validation, test redirection, SendGrid request/notice transport |
| `outcomes.py` | Initial results, failed-to-passed remediation and failure-notice delivery |
| `assignment.py`, `settings.py` | Individual/bulk account assignments and managed workflow settings |
| `templates.py` | Merge tags, sanitized rich/plain email content, saved request/failure wording |
| `report.py`, `brokerage_report.py`, `brokerage_pdf.py` | Daily aggregates, grouped brokerage/branch statistics, branded PDF generation |
| `backup.py` | Consistent online backup, bounded restore staging, and validated offline restore |
| `broker_backfill.py` | Bounded refresh of eligible unsent audits missing broker contacts; preserves delivery history and never sends |
| `office_backfill.py` | Address maintenance for older imported records |
| `development.py`, `simulation.py` | Synthetic preview fixtures and isolated developer/CLI verification |

Keep domain changes in their existing modules; avoid adding another service or moving everything into generic utility folders. Integrations receive configuration explicitly and must retain their development-mode guards.

## Data ownership

The MLS supplies listing, agent, office, and broker facts. Intake stores the information used for the audit locally; this is an audit history, not continuous replication of the MLS. Office backfill retrieves current addresses for older records without reselecting audits.

Application-owned state includes selections, delivery attempts, reviewer assignments, results/issues, templates, settings, application users, and activity history. Assignments reference application user IDs; eligibility follows the active account and its role capabilities. Authenticated identity records who performed a mutation. Bulk assignment validates the entire batch and writes assignments and activity events in one transaction. The separate `audits.assign_self` capability lets reviewers, managers and administrators claim unassigned unfinished audits. Its route accepts no assignee ID, resolves the authenticated active account, checks listing eligibility, and conditionally updates the unassigned audit under a write transaction. Existing revision checks and the conditional update prevent competing claims or takeovers; the usual `audit.assigned` event records the actor. General assignment and clearing still require manager/admin `audits.assign` permission.

Test/production persist SQLite at `/app/data/audit.sqlite3`. The generated session signing key is stored beside it unless overridden. Development creates a fresh temporary directory per app startup, strips live settings, and seeds synthetic records. It never opens the configured live database.

Schema version 14 initializes transactionally. Version 2 replaced the development-only reviewer roster with account assignments; version 3 adds a singleton table for the managed brokerage cooldown. Initialization supports baseline/version-1/version-2/version-3/version-4/version-5/version-6/version-7/version-8/version-9 databases and preserves the saved selection percentage. Version 4 adds a singleton workflow-settings row for broker cooldown and listing window; missing rows use environment defaults. Version 5 adds an optional Asana task URL to audits and preserves existing records and settings. Version 6 adds nullable listing board provenance; missing historical values stay unverified until read back from the MLS. Version 7 adds nullable agent MLS identifiers; missing historical identifiers remain ineligible until backfilled, and `NONMEM` listings are excluded. Version 8 adds the office calendar and nullable response deadline/receipt fields without rewriting historical sends or results. Legacy deadlines are derived from accepted send time plus 24 hours. Version 9 adds a singleton managed eligibility policy and nullable agent membership classes. Unknown historical classes remain visible but cannot send mail. Version 11 adds a request_schedule singleton with default-preserving request weekdays and response deadline rules. Version 10 is reserved for the independent paperwork-ingestion PR. It refuses unknown newer versions. See [deployment](DEPLOYMENT.md) for migration and recovery constraints.

## Selection and delivery lifecycle

Schema 13 added `deleted_listings`. Existing tombstones continue to reserve MLS source keys and internal IDs for listings deleted before audit cancellation was introduced.

Schema 14 adds a nullable `audits.cancelled_at` timestamp. Audit cancellation records the manager or administrator in the activity log, excludes the audit from the open queue and future delivery, and preserves the listing, original result, and delivery attempts. Cancellation and delivery claims use serialized database writes so a cancellation cannot overtake an email in progress.

1. Intake queries Active listings from the rolling window, extended to cover the last successful intake boundary after downtime.
2. Unique source identifiers exclude previously processed listings. New records enter a binomial selection target using the managed percentage.
3. Office and broker cooldowns and the brokerage cap remove ineligible candidates. The draw weights eligible offices by the square root of their listing volume and selects each office and broker at most once per run. The intake transaction counts the rolling 30-day cap after saving the current batch and consumes slots as it selects audits.
4. An audit and its recipient routing are committed before SendGrid is called. Missing/invalid contacts leave a visible failure.
5. Each send attempt is recorded. Accepted sends become `email_sent`; explicit errors become `email_failed`; a lost response can become `email_unknown`.
6. Accepted requests store a UTC deadline computed from the send-time office calendar and request-policy snapshot. Default policy remains 24 elapsed hours after acceptance. Staff record response receipt independently; neither calendar edits nor receipt corrections reset deadlines. An accepted original request can receive one result. Passed results send no notice; failed results retain issues and a separate notice delivery history.

Pending requests resume during an eligible office window. Send time must be on an allowed request weekday, inside managed office hours and outside holidays. Strict elapsed deadlines must also land inside office hours; alternative policies roll them forward or count business days. The scheduler drains the committed pending queue on every tick, independently of daily intake completion. Manual request retries follow the same calendar and queue when outside the window. Explicit failures can be retried without creating another audit. Unknown deliveries are never automatically resent. Service startup converts interrupted sending states to unknown and interrupted runs to failed. Test audits cannot later send production requests or failure notices.

The scheduler checks every five minutes after 08:00 in `APP_TIMEZONE`. Completed intake suppresses another scheduled run that day; failed intake can retry. The Active-only rule still excludes listings that became inactive during downtime.

## Identity and mutations

Initial results remain single-assignment. A dedicated remediation action permits only `failed` → `passed` under a write transaction, preserving issues, assignment, Asana links and all delivery records. It updates the current outcome timestamp and appends `audit.remediated` with the authenticated actor and the original failure timestamp. Reporting uses the current outcome; the result page retains the original failure and notice history. Remediation makes no external calls, blocks while a failure notice is sending, and prevents subsequent failure-notice claims through the existing failed-outcome check. It uses the existing schema and mutation protections.

Test/production require signed Access identity with the configured issuer/audience and an active application role. Unknown/disabled identities are denied. Bootstrap administrators are protected. Development has a fixed demo administrator.

Mutations check capability, origin, CSRF token, bounded form input, and the rendered activity revision. Successful changes append activity history. Stale forms are rejected rather than overwriting newer work. The admin-only `backups.manage` capability permits consistent backup downloads and bounded multipart restore uploads. Uploads validate an isolated migrated copy and retain the original schema in a private staging directory, without replacing live records. Actual restore remains an operator CLI action with the service stopped.

## Validation and deployment

Regression tests cover workflows and denied HTTP paths with synthetic data and mocked providers. Container smoke tests exercise the actual Gunicorn image, persistent restart, and disposable previews. See [Contributing](../.github/CONTRIBUTING.md) for commands and [Deployment](DEPLOYMENT.md) for operations. The deployment entry point is unchanged.

`asana.py` constructs a bounded, URL-encoded manual draft for recorded failed audits and validates saved HTTPS task links against the exact `app.asana.com` host and task paths. It makes no outbound requests. The outcome view provides complete copyable details and records saved/removed links through the existing role, CSRF, origin, revision, and activity controls. No Asana status synchronization is performed.

`board_scope.py` enforces Cornerstone membership for audit mutations and provides the no-mail board/agent identifier backfill. RESO Web API queries require `OriginatingSystemName eq 'Cornerstone'` and `ListAgentMlsId ne 'NONMEM'`, and both the returned rows and local selection reject foreign/missing provenance, empty agent MLS identifiers, and normalized `NONMEM` identifiers. Scoped list queries, counts, daily/brokerage reports, and PDF exports use the persisted board and agent MLS identifier. Request and failure-notice delivery also recheck that provenance, so old pending requests cannot bypass the boundary.

## Managed eligibility policy

`eligibility.py` owns normalized exclusions, persisted business rules and reason reporting. `board_scope.py` combines them with the fixed Cornerstone/NONMEM boundary. Each database connection registers `listing_allowed`, loading one policy snapshot inside the caller's transaction for consistent scoped lists/reports/cooldown history. The RESO client uses a run snapshot to build MLS-ID query exclusions and reads agent membership before any office/broker enrichment. Intake rechecks the current policy under its write transaction; missing membership classes fail the run without processing those listings. Delivery always rechecks current rules immediately before claiming a send. Refresh detects concurrent policy changes and saves no partial update. `eligibility_backfill.py` classifies historical agent snapshots without changing audit state or delivering mail.

The integration client is named `ResoClient`/`ResoError`. Historical `BridgeClient`/`BridgeError` imports, `bridge.py`, config attributes and database key names remain compatible. The preferred RESO_* environment variables and `inspect-reso` command describe the standard; the provider-specific endpoint and default field map are configuration. See the configuration guide for authentication and dataset portability requirements.

## Request scheduling policy

`request_schedule.py` owns the immutable RequestPolicy, validation, database read/write and email summary. It is independent from listing selection and office hours. `save_calendar` validates the hours, holidays and policy before saving all settings and one activity event in a single revision-checked transaction. Existing rows and missing policy rows use strict one-day elapsed deadlines and every weekday allowed, preserving current behavior. No saved send times, deadlines or receipts are recalculated by settings changes.

`office_calendar.py` calculates deadlines and future eligible request windows using the policy. Elapsed arithmetic uses UTC; business-day arithmetic counts office-open local dates, ignores request weekday restrictions for response dates, and rolls out-of-hours target times forward. DST gaps advance to the first valid instant, repeated wall times choose the first occurrence. Searches are bounded to 740 dates to cover the maximum 366 explicit holidays plus a 30-business-day period. An empty send-day set pauses requests; intake remains daily. `deliver_audit` captures calendar/policy while claiming an attempt and uses that same snapshot after provider acceptance, even if settings change during the send. Request email uses that snapshot's response-period summary. Legacy NULL deadlines continue to fall back to the original accepted send plus 24 hours, independently from current settings.

Schema 12 adds optional `request_schedule.send_time` with an empty default. Delivery and next-window calculation enforce this earliest local wall time through `local_instant`, including DST handling. Intake remains independent at 08:00. Existing schedules and accepted deadlines are preserved.
