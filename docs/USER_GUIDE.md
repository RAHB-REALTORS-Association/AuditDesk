# AuditDesk staff and manager guide

See the [documentation index](README.md) for operator, configuration, and developer guides.

Open the AuditDesk HTTPS address and sign in through Cloudflare Access. If identity succeeds but AuditDesk denies access, IT must grant your email an active application role.

| Role | Capabilities |
| --- | --- |
| Reviewer | View shared audits/listings/runs, assign unassigned unfinished audits to themselves, refresh unsent audit data, record pass/fail results, retry failed emails, read reports and export brokerage PDFs |
| Audit manager | Reviewer capabilities plus individual/bulk assignments, audit cancellation, selection percentage and email templates |
| IT administrator | Manager capabilities plus access management and activity-log export |

No one receives a role automatically merely by signing in. IT can change or disable access under **Manage → Access**. Changes take effect on the next request. Bootstrap administrators are protected from demotion. Active accounts with permission to record audit results are available for assignment. Reviewer, Audit manager, and IT administrator roles currently have this permission. The activity log records the authenticated person making each change.

IT can use **Delete person** in **Manage → Access** to remove an account and revoke access. Confirming deletion clears that person's audit assignments while preserving audits, results, email attempts, and activity history. Your own account, bootstrap administrators, and the last active administrator cannot be deleted.

## Cancel an audit

Audit managers and IT administrators can choose **Cancel audit** in the **Audit queue**. Check the property and type its MLS number to confirm. The audit leaves the queue, and any unsent audit emails are stopped. If delivery is in progress, wait for it to finish before cancelling. **Listing history** shows the audit as **Cancelled** and retains the original result and delivery history. The activity log records who cancelled it.

## Refresh corrected listing data

After an upstream data issue has been corrected, open **Audit queue**, select up to 20 affected audits, and choose **Refresh selected from MLS**. AuditDesk fetches each listing by its MLS listing key, refreshes office, agent, and broker contacts, and rebuilds the recipients. The listing's age does not restrict this lookup.

Only pending or explicitly failed original requests without an audit result are refreshed. Sent, sending, uncertain-delivery, and completed audits are skipped. Refresh preserves selections, assignments, and email-attempt history and sends no email. Review the recipients and delivery detail, then use **Retry email** when ready. Missing or invalid contacts remain flagged; listings that no longer meet the Cornerstone/member rules cannot be sent. Test mode still redirects delivery to the configured administrator.

MLS API errors or conflicting record changes reject the refresh without saving a partial batch. Refresh is unavailable in the synthetic development sandbox.

## Development previews

A PR preview opens without login as Demo Developer. The DEVELOPMENT SANDBOX banner identifies synthetic data. Delivery records are simulated and no email can be sent, including failed-audit notices or retries. Edits, assignments and results are available for UI testing and reset on restart. Real keys and enable flags cannot activate integrations.

## Everyday audit work

**Audit queue** contains audits awaiting review and failed audits requiring follow-up. A pass, including after remediation, removes the audit from this queue without deleting any records. **Listing history** retains every considered Cornerstone member listing, including those not selected for audit. Use its **Audit outcome** filter to find passed, failed, cancelled, pending or unselected listings, and choose **View audit** for the full result and preserved failure history. Reports continue to include all saved audits.

### Office calendar and queued requests

Audit managers and IT administrators configure **Manage → Hours & holidays**. Set opening and closing times for each weekday; leave both blank for closed days. Defaults are 8:30 a.m.–4:30 p.m., Monday–Friday, in the deployment's office timezone (normally America/Toronto). Enter holidays, observed holidays, and full-day closures as YYYY-MM-DD dates, one per line. No holidays are imported automatically.

Daily intake and selection still consider weekend and holiday listings. Configure **Allowed request-send days** independently from office opening days. A request sends only on a selected weekday, within office hours and outside holidays. All weekdays are allowed by default, so existing office hours still control which days can send. Clear every send day to pause request delivery without stopping intake. These settings do not change failure-notice delivery.

Set **Response period** to 1–30 days and choose a **Deadline policy**:

- **Strict elapsed days** counts 24 elapsed hours per day and sends only if the resulting deadline is in office hours. The default is one day: with Monday–Friday office hours, sending is effectively Monday–Thursday. DST can shift the deadline's local clock time.
- **Elapsed days, next opening** first waits the selected number of 24-hour periods, then moves a deadline outside office hours or on a closure to the next opening.
- **Business days** counts office-open dates, skipping closed weekdays and holidays, then uses the local send time on the target date. A target time before opening or at/after closing moves forward to the next opening. Response days use the office calendar, regardless of which weekdays allow sending. Local clock time is preserved across DST where possible; nonexistent times advance past the clock gap, and repeated times use their first occurrence.

For one-day requests sent Friday at 10 a.m., with Monday–Friday 8:30–16:30 hours and no holiday: strict mode holds the request; next-opening mode permits Friday sending and sets Monday 8:30 a.m.; business-day mode sets Monday 10 a.m. Select Friday as an allowed send day to use the latter options. Existing behavior stays the default until a manager changes it.

Outgoing original requests include a response-period policy summary in both plain and rich email. Review saved request-template wording if it mentions a fixed 24-hour limit before changing the response policy.

The enabled scheduler checks the pending queue every five minutes, even after that day's intake has completed. Explicit failures require Retry email; retrying outside a suitable window queues the corrected request. Email enablement, test routing, and uncertain-delivery safeguards still apply. Calendar changes affect queued requests and never move deadlines for sent requests. Failed-audit follow-up notices retain their existing manual workflow.

### Broker response timers

**Broker response** in Audit queue shows time remaining, an amber warning in the final four hours, or how long a request is overdue, alongside its exact local due time. The clock starts when SendGrid accepts the original request, using provider acceptance rather than confirmation that the member read it. Queued/failed requests have no running timer; uncertain delivery is explicitly identified. Existing sent requests use their recorded send time plus 24 hours.

Use **Filters & columns → Broker response** to find overdue requests, requests awaiting a response, or responses awaiting review. **Overdue responses** counts unfinished, sent requests with no recorded response whose deadline has passed. Visible clocks update each minute; reload to refresh counts, filters, and changes made by other staff.

Reviewers can select **Response received** on a row to record receipt now. To enter an earlier actual receipt time, open **Record result** and use the optional office-time field in the Broker response section. Receipt stops the response clock while audit review remains open. It shows whether receipt was within 24 hours or after the deadline. **Reopen response timer** clears an incorrect receipt without changing the original deadline. Activity history records these changes. Recording a result also removes an audit from the open-response queue; it does not invent a receipt timestamp.

1. Review Audit queue. Selected listings, recipients (To and CC), delivery state, reviewer, and outcome are shown together. Failed-audit comments show a short excerpt; choose **View details** to read the full comment on the result page.
2. Choose **Assign to me** in the **Assigned to** column to claim an unassigned unfinished audit, or have a manager assign a reviewer. Unassigned unfinished audits are Not started; assigned unfinished audits are In progress. If an assigned account becomes inactive or loses auditing permission, unfinished work shows Needs reassignment.
3. Once the original request is accepted by SendGrid, choose Record result. A pass records the result without another email. For a failure, describe the issues, preview the notice, then record and send. Each audit receives one result.
4. Retry an explicitly failed email from the queue. An unknown delivery means SendGrid may have accepted it: contact IT to inspect provider delivery records before any intervention.
   Once a failed listing has been corrected, open **View details** and choose **Mark remediated and passed**. This records your confirmation, updates the current outcome and reports to passed, and sends no email. The original failure issues, notice history and linked Asana task stay available. If a failure notice is currently sending, wait for it to finish before marking remediation. Asana tasks are managed separately.
5. Use daily and brokerage reports for the app's intake history. Missing intake is not a zero day, and rates exclude pending results where appropriate. PDF export reflects the selected period.

Test mode redirects all messages to the configured administrator, and the banner shows that mode. Normal production pages do not display an email banner; check **Manage → Selection → Service configuration** for delivery and environment status. EMAIL_ENABLED=false blocks all sends even in test mode. A recorded result may therefore have a pending notice until email is enabled and a permitted person resumes it.

## Choose visible columns

Use the **Columns** button at the right of a list header to show or hide columns. Its chooser floats over the list; click outside it or press Escape to close it. Audit queue, listings, scheduled runs, daily reports, brokerage statistics, and the activity log each remember their own choices in your browser. The identifying column, audit selection checkboxes, and audit actions stay visible. **Show all columns** restores the default view. Press Escape to close the control.

Hiding columns changes the screen only. Sorting, bulk selection, branch expansion, and CSV/PDF exports still use the underlying records. If browser storage is unavailable, your choices apply until the page is refreshed.

## Manager controls

Selection settings apply to newly processed listings. Office and broker cooldowns and the brokerage cap can reduce the count below the draw target.

Offices with the same MLS brokerage name share a fixed 30-day cap of 5% of eligible new listings, rounded down, with at least one selection allowed. A brokerage can have one selection from its first listing and a second at 40 listings. AuditDesk ignores capitalization and extra spaces in brokerage names, as it does in brokerage reports. Listings without a brokerage name use the MLS office ID when available. The cap counts listings first processed during the window, including the current batch, and retained audits selected during that window, including cancelled audits. It applies independently of the managed daily selection percentage.

Email editors provide preview and Save. Save applies to future requests and retries. Preview never sends. Failed-notice wording is managed separately. Invalid input remains in the editor for correction.

If another change occurs while a form is open, AuditDesk rejects the stale save. Use Back to retain entered text, copy it if necessary, then refresh and review the latest record before submitting again.

## Troubleshooting

- **401:** Your Access identity is missing, expired, or invalid; sign in again. IT should check issuer/audience configuration if it persists.
- **403:** Your application role, access status, request origin, or session token does not allow the operation. Reload before retrying a form; contact IT for role changes.
- **409:** The record revision changed. Refresh before saving.
- **429:** Wait one minute before submitting more actions.
- **500:** Give IT the displayed request ID; do not include tokens or credentials.

IT owns runtime configuration, backups and recovery. AuditDesk intentionally does not expose integration secrets in its interface.


## Edit the audit email

Open **Manage → Audit request email** in the staff sidebar. Edit the subject and body, use the `{{merge_tags}}` buttons to insert listing details, and select **Preview changes** to review the rendered message without saving or sending. Select **Save template** when it is ready. The saved wording is stored in the audit database and applies to future scheduled sends and manual retries without restarting the app. Previously sent emails are unchanged.

Select text in the message body and use **B**, **I**, or **U** to apply bold, italic, or underline. Preview shows the formatted email. SendGrid receives both a formatted HTML body and a readable plain-text version. Existing saved plain-text templates remain editable and are converted to the rich editor when next saved.

Available merge tags are `{{mls_number}}`, `{{address}}`, `{{agent_name}}`, `{{brokerage_name}}`, `{{broker_name}}`, and `{{broker_first_name}}`. The broker's first name comes from the MLS `MemberFirstName`. Older saved listings use the first name from `MemberFullName` when available. The body must contain the first four tags so every request identifies the listing and agent. An unknown or incomplete tag is rejected before saving. The editor shows the test-mode recipient diagnostic in its preview while TEST MODE is active.


## Record an audit result

After the original request email is accepted, open **Record result** on its Audit queue row. **Mark passed** records a pass without sending another email. For a failed audit, enter the issues, select **Preview failed notice** to review the rendered message and recipients, then select **Record fail and send notice**. The issues are saved with the audit and included through the `{{issues}}` merge tag. Each audit can receive one result, preventing duplicate failed-audit notices from repeated submissions.

Edit the follow-up wording under **Manage → Failed-audit email**. Its subject and body support the same bold, italic, and underline controls and merge tags as the original request, plus `{{issues}}`. The failure body must include `{{mls_number}}`, `{{address}}`, and `{{issues}}`. A failed SendGrid attempt can be retried from Audit queue without recording another result; uncertain sends are not automatically retried. In test mode, the notice goes only to `ADMIN_EMAIL` and obeys the test-window cutoff. A test audit cannot later send a production failure notice to a broker.


## Track who is working on an audit

Any active reviewer, Audit manager or IT administrator can use **Assign to me** in **Audit queue** for an unassigned, unfinished audit. The server uses the signed-in account; reviewers cannot choose another person, take over assigned work or clear assignments. The button disappears after assignment. If someone claims or changes the audit while the page is open, refresh before retrying. Completed audits cannot be claimed. Claiming an audit records the actor in activity history and does not send mail, change response receipt/deadlines or record a result.

IT manages accounts and roles under **Manage → Access**. Only active accounts whose role permits auditing appear in assignment dropdowns. There is no separate audit-team list. Audit managers and IT administrators can choose an account in the **Assigned to** dropdown and save to assign or reassign work.

For bulk assignment, select audit rows with their checkboxes, or use the heading checkbox to select all displayed audits (up to the latest 200). The toolbar shows the selection count. Choose an account under **Assign selected to**, then select **Apply to selected**. Choose **Unassigned — clear assignment** to remove assignments from the selected rows. **Clear selection** unchecks rows without changing their assignments. Selection survives table sorting, but resets after saving or refreshing.

The **Work status** column shows **Not started** when no one is assigned, **In progress** when an eligible account is assigned, **Needs reassignment** when that account is unavailable, and **Follow-up required** after a failed result. Passed audits leave the queue and remain available in **Listing history**. Clearing an assignment returns an unfinished audit to **Not started**. Assignment changes do not send email or change results. Bulk changes save together: an invalid account, missing audit, or stale form rejects the whole batch. Each changed audit records the authenticated actor in the activity log.


## Change selection settings

Open **Manage → Selection** to set a percentage from 0% to 100%, with up to two decimal places. The saved value applies to new listings in future runs without restarting the app. It does not reselect listings already processed, change earlier audit records, or reopen an ended test window. The setting is stored in the audit database; `AUDIT_RATE` is the starting value until a manager saves a percentage.

The **Brokerage cooldown** control sets how many whole days must pass before another listing from the same brokerage office can be selected. Choose 0–365 days; 0 removes the wait between runs, while the existing one-selection-per-office-per-run limit still applies. The saved value applies to future selections and does not change earlier audits. `BROKERAGE_COOLDOWN_DAYS` supplies the starting value until a manager saves a cooldown. The broker cooldown remains a separate configuration setting. Audit managers and IT administrators can change these settings.


## Review daily audit volume

Open **Management → Daily audit report** for the past 90 local calendar days. It shows the number of unique new Active listings first processed by the app each day, how many were selected for audit, and the audited percentage. Manual test runs are included. Days with no completed run show unavailable values rather than a misleading zero; a completed run that found no new listings shows zero. The report is calculated from the persistent listing, audit, and run records, so it survives dashboard restarts. It does not represent all listings in the MLS if the app missed a daily intake.


## Review brokerage statistics

Open **Management → Brokerage statistics** to compare brokerages for a rolling 3-month, 6-month, or 1-year period. Each row shows unique new Active listings first processed by the app, how many received an audit selection, the audited percentage, and passed and failed counts and rates. Pass and fail rates use completed audits only; pending audits are excluded, and a rate is unavailable until the brokerage has a completed audit. Branches with the same brokerage name (ignoring capitalization and extra spaces) are combined into one row, with their counts and rates calculated together. Select **View branches** to see each office's MLS profile address and its own counts and rates; brokerage rows remain grouped while sorting. Listings without a brokerage name retain their MLS office ID as a separate group. Manual test runs are included. Use **Export branded PDF** to download a management report for the selected period, including all branch addresses. Both views show when app history begins; an earlier portion of a selected period cannot be filled from missing intake history. PDF support is included in the locked runtime dependencies. If export is unavailable, ask IT to verify the deployed environment.

Scheduled runs show **Completed with email errors** when intake succeeded but request delivery failed, including missing or invalid recipients. Check Audit queue for the affected audit and its delivery detail. Older completed runs also surface unresolved email errors. **Completed with pending email** means the requests are waiting for delivery, such as when email is disabled; it does not mean mail was accepted.

Use **Filters & columns** above a list to search records, combine status checkboxes, and hide optional columns. Filters remain in the URL; column choices stay in this browser. Use the controls below each table to choose 10, 25, 50, or 100 rows and move between pages. History search and sorting cover all matching records, including older records beyond the former recent-history limits. Brokerage pagination counts brokerage groups and keeps their branches together. List filters and pagination do not narrow exports: brokerage PDFs include the full selected period; activity CSV includes the most recent 10,000 events.

Bulk audit selections remain selected when paging, filtering, or sorting in the same browser tab (up to 200 audits). The selection count identifies selections outside the current page. **Select all** selects only this page; **Clear selection** clears the entire batch. A successful bulk assignment clears the batch.

The **Manage** workspace groups Selection, Audit request email, Failed-audit email, and Access. Sections follow your role: Audit managers can edit selection and email wording; only IT administrators can change access. Selection includes the office cooldown, broker cooldown (0–365 days), and initial listing window (1–168 hours). Saved settings affect future runs, survive restart, and are recorded in the activity log. A longer listing window still excludes previously processed listings; catch-up after downtime may extend it. The Service configuration panel shows the schedule, environment, and delivery switches so staff can see why work may be paused. IT changes those deployment controls outside the app.

## Backup and recovery

IT administrators can open **Manage → Recovery** in test and production. **Download backup** creates a consistent SQLite snapshot while the app stays online. It includes records, settings, and access grants; store it in approved encrypted storage. Integration credentials and the session signing key are outside the database and need separate operator backup.

To prepare a restore, upload an AuditDesk SQLite backup (up to 512 MiB) and choose **Validate and stage backup**. The app checks integrity, schema support, migration, and administrator access on a separate copy. It shows the original schema, record counts, SHA-256, and the exact restore command. Uploading does not change live records. Staged uploads remain in the private `restore-uploads` directory beside the database until IT removes them.

Take a current backup, stop AuditDesk in Coolify, and run the displayed command in a one-off container using the same persistent volume and runtime identity configuration. Restore preserves a pre-restore snapshot and replaces the database atomically. Restart and verify login and record counts. Newer changes are lost when restoring an older backup; check email history before resuming mail. Use a backup supported by the chosen image when rolling back. Recovery is unavailable in disposable development previews.

Selection settings use one form and **Save selection settings** button. Office cooldown applies to the brokerage office; individual broker cooldown follows the broker across offices. All four values are validated and saved together, and apply to future runs.

## Failed-audit Asana follow-up

Failed audits show a **Create Asana task** action directly in Audit queue. It opens a prefilled draft with the MLS number, property, recorded issues, and an AuditDesk link. Review it in your own Asana account, choose the project and assignee, then create the task. The button never creates a task automatically.

Use **Review or copy follow-up details → Copy follow-up details** if prefilling fails or the issues are long. Long drafts contain an abbreviated description and link to the full audit; the copy field always includes all recorded issues. If clipboard access is blocked, select and copy the text manually.

Choose **Link task / copy details** in Audit queue to open the follow-up page. Recording a failed result also takes you directly there. Paste the created task URL into **Asana task link** and save. This replaces the draft button with **Open Asana task** to help avoid duplicates. Clear the field and save to remove the association. Reviewers, managers, and administrators can save links; changes appear in activity history. Linking does not change the audit result, send mail, or track Asana completion.

The handoff uses an undocumented Asana task-creation URL, verified by staff. No API credentials, OAuth application, project IDs, or Asana administration are required. Staff own the Asana project and follow-up workflow.

## Cornerstone audit eligibility

AuditDesk only imports and displays listings whose MLS `OriginatingSystemName` is **Cornerstone**. BRREA/Brantford, other board values, and missing board values are excluded. This is an enforced eligibility rule, not a removable list filter. Office or broker names cannot establish board membership. Cornerstone-originated interboard listings can still belong to nonmember agents: listings whose MLS `ListAgentMlsId` is `NONMEM` are excluded before broker/contact lookup, selection, and email. A missing broker email alone does not establish interboard status; eligible member listings retain the contact-error workflow.

Older databases did not store the board or agent MLS identifier. Those records are retained but hidden from listing/audit views and reports until IT verifies their board and agent MLS identifier using `backfill-listing-boards`. An unverified, nonmember, or other-board listing cannot be assigned, have a result recorded, send/retry audit mail, or start an Asana follow-up. A notice identifies how many records await verification. Existing recorded history is not deleted.

## Manage listing eligibility

Open **Manage → Listing eligibility** to exclude membership classes or specific agent MLS IDs. **NL7** is the default exclusion for super subscribers. Cornerstone-only listings and the NONMEM interboard exclusion are always enforced. Use one code per line or commas; matching ignores capitalization. Clear a field to remove its optional exclusions.

**Preview rules** shows how the proposed values affect stored listing snapshots, including exclusion reasons and up to 10 recent examples. Preview does not save, query the MLS, select audits or send mail. **Save eligibility rules** applies the policy to future intake and to unsent requests/retries. Existing records are retained; known excluded records disappear from ordinary lists and reports but remain represented in this preview. Managers and administrators can manage these rules.

An unverified membership class cannot be selected or sent. IT can verify historical classes without sending email. For an unsent audit, **Refresh selected from MLS** updates the listing and contacts; review it before explicitly retrying a failed email. Changes to eligibility do not automatically retry failed requests or reselect earlier listings. The initial intake window remains under **Manage → Selection**.

Audit queue uses compact action icons. Hover over a row or move keyboard focus into it to reveal available actions; each icon has a descriptive label and hover title. Touch devices show the controls continuously. Availability still depends on your role and the audit state.

If the office has no usable Broker of Record contact, the app checks its active Broker of Record/Broker Manager roster and then its explicit head-office chain. The intended recipient shows the resolved contact; the listing keeps its original brokerage. Invalid, inactive or ambiguous contacts remain blocked. After upgrading, IT can run `backfill-broker-contacts` to repair eligible unsent requests in bulk. Staff can use **Refresh selected from MLS** for later upstream corrections and explicitly retry failed email after checking the intended recipients. Full NL7 membership labels are excluded automatically.

### Request email time

Set **Request email time** under **Manage → Hours & holidays** using `APP_TIMEZONE` local time. Requests cannot send before that time; later office opening, closed days, holidays and deadline policy can delay them further. Automatic delivery checks every five minutes and catches up after downtime; this is an earliest send time, not an exact-minute guarantee. Queued requests and manual retries use the setting. Leave blank to preserve existing calendar-based delivery. Daily listing intake remains at 08:00, and failed-audit notices are unchanged. Sent response deadlines stay fixed.
