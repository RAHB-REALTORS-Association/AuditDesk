# Changelog

## Unreleased — brokerage report test clock

- Anchor the brokerage statistics page-render tests to the same fixed reporting date as their statistics assertions. The rendered page previously followed the real current date, so the tests broke once real time moved past the seeded listings' three-month window. Test-only change; no production behavior change.

## Unreleased — CI Pillow audit ignore

- Ignore CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9, Pillow 13.0.0, medium) in the CI pip-audit step. No upstream fix has been released, so the dependency check failed on every push and pull request. Remove the ignore once a patched Pillow release is available.

## Unreleased — audit cancellation error handling

- Show fixed messages for audit cancellation rejections and keep unexpected error details out of the response.

## Unreleased — rolling brokerage audit cap

- Share a rolling 30-day selection allowance across offices with the same MLS brokerage name. Allow one selection at low volume and a second at 40 eligible listings.

## Unreleased — Dependabot auto-merge

- Validate the runtime lockfile against its manifest in CI and auto-merge eligible Dependabot updates after the current PR commit passes CI. Use the pip-tools filenames Dependabot recognizes.

## Unreleased — audit cancellation

- Audit managers and IT administrators can confirm the MLS number to cancel an audit from the Audit queue. Listing history retains the listing, original result, and delivery history. Cancellation stops unsent notices and requests.

## Unreleased — manager listing deletion

- Audit managers and IT administrators can delete a listing from Listing history after typing its MLS number. AuditDesk records the deletion and skips the same listing in future imports.

## 2026-11-23 — Gunicorn runtime update

- Upgrade the installed Gunicorn runtime to 27.0.1 and align the permitted range with version 27. Preserve the single-worker, four-thread deployment configuration.

## 2026-11-16 — Python runtime update

- Upgrade the container runtime to Python 3.15 and run verification and release checks with the same Python version.

## Unreleased — audit queue and listing history

- Rename Audit history to Audit queue and exclude passed audits, including remediated passes, before search, filtering and pagination. Failed audits remain open with Follow-up required work status; their initial broker response is labelled Reviewed.
- Rename Listings considered to Listing history. Retain all considered listings with an audit outcome filter, sortable outcome column and View audit links, including full passed/remediated history. Reports and stored records remain unchanged.

## Unreleased — failed-audit remediation

- Let reviewers mark a corrected failed audit as remediated and passed from its detail page. The action sends no email, preserves original issues and delivery/task history, and records the actor and original failure timestamp in activity history. Current reports count the audit as passed.
- Protect remediation with existing role, CSRF, origin and stale-form checks. Reject repeated transitions and wait for an in-flight failure notice before permitting remediation. No schema change is required.

## Unreleased — compact audit comments

- Limit failed-audit comments in Audit history to a two-line excerpt with a View details link. The full comment remains on the audit result page.

## Unreleased — production interface

- Remove the production email banner from normal pages. Delivery status remains available under Manage → Selection → Service configuration.
- Show one Recipient column with To and CC, simplify failed-notice preview labels, and remove the routine LIVE badge from the Status column.

## Unreleased — configurable request email time

- Add an optional local request email time under Hours & holidays. Queued requests and retries wait until that time while respecting send weekdays, office hours, holidays and deadline policy. Blank preserves existing behavior.
- Schema 12 preserves existing schedules and sent deadlines; daily intake and failed-audit notices retain their existing schedules.

## Unreleased — GitHub Actions dependency consolidation

- Consolidate five Dependabot updates across verification and release workflows: Checkout v7, Setup Python v6, Buildx v4, Docker Login v4, and Build Push v7.
- Group future GitHub Actions version updates into one weekly PR and security updates separately.

## Unreleased — security alerts and dependency consolidation

- Sanitize staged restore filenames, enforce staging-directory containment, and reject symlinked staging directories. Escape SQLite file URIs so recovery also works in paths containing URI punctuation.
- Escape the Asana hostname dots in the handoff regression test.
- Consolidate the five pending Python dependency updates: FileLock 4.2.4, Gunicorn 26.2.0, ReportLab 5.0.1, tzdata 2026.5, and a PyJWT minimum of 2.15.1 (already pinned). Update runtime pins and group future Dependabot version/security updates separately.

## Unreleased — configurable request days and deadlines

- Add independent send-weekday controls, a 1–30 day response period, and strict elapsed, next-opening, or business-day deadline policies under Hours & holidays. Defaults preserve the existing one-day behavior; calendar closures still govern availability.
- Apply the saved policy to queued requests, retries and next-window hints; freeze each accepted request's deadline using its send-time policy snapshot. Include the response-period policy in outgoing requests and label received responses against their stored deadline.
- Add the request-schedule singleton in schema 11, preserving existing office hours, holidays and sent records. Schema 10 is reserved for the separate paperwork-ingestion PR.
- Update the existing Pillow dependency to 13.0.0 to resolve the vulnerabilities reported by the required dependency audit.

## Unreleased — reviewer self-assignment

- Let reviewers claim unassigned, unfinished audits using **Assign to me** in Audit history. Resolve the assignee from authenticated identity, reject competing claims and completed work, and record the assignment in activity history.
- Keep assigning other accounts, clearing assignments and reassigning existing work restricted to Audit managers and IT administrators. No schema or configuration change.

## Unreleased — broker contact recovery

- Resolve missing broker contacts from qualified active office roster members and explicit head-office links. Prefer Brokers of Record before Broker Managers; keep ambiguous, inactive or invalid contacts blocked and bound roster/parent traversal.
- Match full membership labels such as `NL7 - Authorized User Subscriber with Input` against managed codes for both existing records and new intake.
- Add `backfill-broker-contacts` to repair eligible unsent audits missing a usable broker email in resumable batches without selecting audits or sending mail. Schema remains version 9.

## Unreleased — RESO Web API terminology

- Describe the MLS integration using the RESO Web API standard, with Bridge identified as the current ITSO provider. Use MLS wording for staff refresh controls and integration errors.
- Prefer RESO_* configuration, ResoClient/ResoError, and inspect-reso while retaining existing Bridge names for compatibility. Document dataset mapping, authentication and eligibility requirements when configuring another MLS service.

## Unreleased — audit row actions

- Replace text-heavy audit actions with labelled icons, revealed on row hover or keyboard focus and kept visible on touch devices. Preserve the existing forms, permissions and delivery behavior.

## Unreleased — managed listing eligibility

- Show progress during membership verification and report interruptions with instructions to resume; retain each committed record.
- Align the eligibility editor and preview panels with consistent spacing between cards, introduction, fields and expanded source details.
- Add Manage → Listing eligibility with validated exclusions, role enforcement, unsaved-rule previews and exclusion reasons.
- Persist configurable membership-class and agent MLS-ID exclusions, defaulting to NL7, while keeping Cornerstone and NONMEM boundaries mandatory.
- Apply the same exclusions to intake, selection, requests, refreshes, history and reports. Require a verified membership class before selecting or sending new requests.
- Upgrade additively to schema 9 and provide membership-class verification for historical snapshots without sending mail.

## Unreleased — office calendar and response deadlines

- Manage opening/closing times by weekday and explicit holidays/office closures under Hours & holidays.
- Continue daily selection on weekends and holidays while holding requests until both sending and the 24-hour deadline fall during office availability; drain queued requests independently of daily intake completion.
- Add visible countdowns, overdue response counts and filters, and independently recorded response receipt times with correction and activity history.
- Upgrade additively to schema 8; preserve prior send times/results and derive legacy deadlines from actual accepted sends. Back up before upgrade; schema-7 images require a pre-upgrade backup for rollback.

## Unreleased — account deletion and listing recovery

- Add confirmed person deletion under Manage → Access, preserving audit history and clearing assignments; protect bootstrap administrators, your own account, and the last active administrator.
- Refresh up to 20 selected failed or pending audit requests from Bridge after upstream listing/contact corrections, rebuilding recipients without sending email.
- Preserve selection and delivery history, recheck Cornerstone/member eligibility, skip sent or completed audits, and reject conflicting or incomplete refresh batches.

## Unreleased — Manage, list controls, and delivery visibility

- Group selection settings, request/failure email wording, and account access under one role-aware Manage workspace.
- Persist brokerage office cooldown, broker cooldown, and initial listing window; apply validated business settings to future runs and record changes in activity history.
- Upgrade to schema version 4 additively, preserving saved selection percentages, office cooldowns, and audit data from version 3.
- Combine search, status filters, and column visibility in one compact list control.
- Add row counts and First/Previous/Next/Last controls to all six table views; search and sort complete matching histories beyond the former recent-record limits.
- Keep brokerage branches together and retain bulk selections across pages, filters, sorting, and browser Back navigation; exports keep their existing scope.
- Remove the sidebar's daily-selection timezone footer.
- Include recipient-validation failures in scheduled run email error summaries; surface unresolved errors on older completed runs and distinguish pending mail.
- Keep completed intake from being repeated merely because a notification failed.

## Unreleased — PDF pagination fix

- Allow large brokerage groups to span PDF pages instead of failing with a layout error.
- Keep brokerage headings with the first branch, label continuation branches with their brokerage name, and repeat table headers.
- Cover multi-page groups and authenticated PDF downloads for all reporting periods.

## Unreleased — email editor fix

- Replace the message-body backing textarea with a native hidden input so only the rich editor is visible.

## Unreleased — mobile navigation icons

- Replace mobile menu text with hamburger and close icons, retaining accessible labels and 44px touch targets.

## Unreleased — list column controls

- Add a compact Columns button in each list header, opening a floating chooser with browser-saved preferences and a Show all columns reset.
- Keep identifying columns, audit selection, and actions visible; retain sorting, branch expansion, bulk operations, and complete exports.

## Unreleased — remove the staff simulation page

- Remove Simulation from staff navigation, tab routing, and presentation styles.
- Keep isolated fixtures and the command-line simulation for developer verification.

## Unreleased — account assignments and bulk operations

- Remove the Audit team page, roster routes, and roster-only controls; active account roles determine assignment eligibility.
- Schema version 2 replaces development roster fields and data with account assignment references.
- Add row selection, select-all, selection counts, and atomic bulk assignment/clearing in Audit history.
- Reject unavailable accounts, missing audits, duplicate selections, and stale batches without partial updates; log each affected audit.

## Unreleased — interface polish

- Give history columns room to read, limit sticky actions to audit history, and unify report/simulation card spacing.
- Normalize editor, outcome, and access-form padding; align checkbox controls and stack forms on narrow screens.
- Align the application shell with Cornerstone Signatures: shared color tokens, system typography, compact navigation, and a separate identity bar.

## Unreleased — repository organization

- Add the MIT license and contributor licensing guidance.
- Separate CLI commands from the compatibility launcher; add the equivalent `python -m audit_app` entry point.
- Split HTML components into helpers, workflow, management, email, and report views; move local HTTP startup into runtime and the email editor script into static assets.
- Rewrite the README with a product overview, quick start, environment comparison, module map, and documentation links.
- Expand the staff guide and add architecture, configuration, contribution, and private security-reporting docs, plus a pull request template.
- Preserve the original handoff as historical project context and focus contributor instructions on current development rules.

## Unreleased — deployment foundation

- Cloudflare Access JWT authentication and application-owned Reviewer, Audit manager, and IT administrator roles.
- Flask/Gunicorn HTTP runtime, CSRF/origin checks, bounded forms, identity-based rate limits, and transactional stale-form protection.
- Authenticated mutation history and CSV export; protected bootstrap administrator access.
- Non-root container, persistent SQLite storage, health endpoint, reproducible dependencies, CI and versioned image releases.
- Portable scheduling and locks; removed macOS launchd services and platform-specific data paths.
- Failed-intake retry and downtime catch-up; test-to-production email protection and disabled-send switch.
- Online backup, validated offline restore, responsive navigation, and operator/user documentation.

- Removed Basic Auth and shared username/password configuration entirely; Cloudflare Access authenticates test/production; development is an open synthetic sandbox. Email delivery now defaults to disabled in configuration as well as containers.

- Disposable development/PR previews: seeded synthetic audits, fixed demo identity, ignored integration credentials, hard Bridge/email guards, no scheduler or volume, and retained form protection.

## Unreleased — administrator recovery controls

- Add Manage → Recovery for IT administrators to download consistent database snapshots and validate/stage restore uploads.
- Check uploaded database structure, integrity, supported schema, migration, and administrator access without changing live state; preserve original backup schema and show counts, SHA-256, and restore instructions.
- Keep replacement offline, preserve pre-restore snapshots, restrict recovery to administrators in test/production, and record export requests and restore staging in activity history.

- Consolidate selection percentage, office and individual broker cooldowns, and intake window into one consistently styled form with an atomic Save action.

- Add a manual Asana follow-up handoff for recorded failed audits: prefilled task draft, complete copyable details, and optional saved task link. No API credentials or synchronization. Schema 5 adds the optional task URL while preserving existing data.

- Make Asana task creation a visible action on failed audit rows, with a separate link for saving task URLs/copying details. Recording a failure opens its follow-up page immediately.

- Style access-denied, validation, missing-page, and server errors with a consistent standalone AuditDesk page, return action, and request ID. Styling works before authentication without exposing application assets.

- Enforce Cornerstone-only intake using Bridge `OriginatingSystemName`, with local checks before selection and every audit action/delivery. Exclude BRREA, other boards, and unverified records from listings, audit history, and reports. Schema 6 stores board provenance; a no-mail backfill verifies historical records without deleting data.

- Exclude Cornerstone-originated interboard listings identified by `ListAgentMlsId = NONMEM` before contact lookup and audit selection. Apply the same restriction to existing audit actions, delivery retries, lists, counts, and reports. Schema 7 stores the agent MLS identifier; rerun `backfill-listing-boards` after deployment to verify existing data. Missing identifiers remain blocked; missing broker emails alone retain the contact-error workflow.
