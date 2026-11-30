# Prose rewrite change log: ops_book/chapters/11_archives_trending.md

Agent P2b, 29 Nov 2026. Changes in document order. Each entry gives the full original and rewritten sentence(s).

### Chapter 11 — Archives, Trending, Reporting and Anomaly Tracking
- BEFORE: Most of these records are never looked at again. The ones that are, are looked at because something has gone wrong, and then they are worth more than anything else the team owns.
- AFTER: Most of these records are never looked at again. Those that are consulted are usually consulted because something has gone wrong, and then they are the most valuable thing the team owns.

### Learning objectives
- BEFORE: Vendor products and software named in this chapter are representative examples, not endorsements.
- AFTER: Vendor products and software are named in this chapter as representative examples; no endorsement is implied.

### 11.1 Why operations keep records
- BEFORE: Memory is not evidence. A log entry written at the time, a command history and a telemetry archive are.
- AFTER: Recollection cannot serve as evidence; a log entry written at the time, a command history and a telemetry archive can.

### 11.2.2 EOSAT-1's packet stores
- BEFORE: The science store holds the record of each image product, not the image pixels. EOSAT-1's images live in the payload's own mass memory and come down by the large-data transfer service, in blocks with a checksum that the ground verifies against the value the spacecraft computed at capture (Chapter 7 §7.7.5).
- AFTER: The science store holds the record of each image product. The images themselves live in the payload's own mass memory and come down by the large-data transfer service, in blocks with a checksum that the ground verifies against the value the spacecraft computed at capture (Chapter 7 §7.7.5).

### 11.2.3 How much history does a store hold?
- BEFORE: The operational consequence is a rule: **the housekeeping store must be dumped at least once per store-length of time**, or history is lost.
- AFTER: Operationally, **the housekeeping store must be dumped at least once per store-length of time**, or history is lost.

### 11.2.3 How much history does a store hold?
- BEFORE: The housekeeping configuration card (NOM-005) changes which reports are generated and how often, and so changes the store's length in time. A change to housekeeping rates is a change to the dump plan.
- AFTER: The housekeeping configuration card (NOM-005) changes which reports are generated and how often, and so changes the store's length in time, and with it the dump plan.

### 11.2.4 Retrieval
- BEFORE: The store is cleared as the playback completes. Two rules follow.
- AFTER: The store is cleared as the playback completes, which gives the following rules.

### 11.3.2 Reading a short-term trend
- BEFORE: A battery voltage that falls for 34 minutes and recovers for 60 is an orbit, not a fault.
- AFTER: A battery voltage that falls for 34 minutes and recovers for 60 is following the orbit.

### 11.3.2 Reading a short-term trend
- BEFORE: - **Contact arcs**, because a gap in the data outside a contact is the link, not the spacecraft.
- AFTER: - **Contact arcs**, because a gap in the data outside a contact comes from the link rather than the spacecraft.

### 11.3.3 Long-term trending
- BEFORE: Raw samples over a year are unreadable; the minimum, mean and maximum of the battery voltage in each eclipse are not.
- AFTER: A year of raw samples is unreadable, whereas the minimum, mean and maximum of the battery voltage in each eclipse can be read at a glance.

### 11.3.3 Long-term trending
- BEFORE: Three rules make long-term trends useful.
- AFTER: Long-term trends are useful only if the team keeps to the following rules.

### 11.4.1 The pass report
- BEFORE: As the template puts it, a pass report that only lists numbers is not a pass report.
- AFTER: The template states plainly that a pass report which only lists numbers is incomplete.

### 11.5.4 Personal logbooks
- BEFORE: They are valuable for learning and for the operator's own memory, but they are not the record. Anything that matters to the next shift or to an investigation goes into the operations log.
- AFTER: They are valuable for learning and for the operator's own memory, but anything that matters to the next shift or to an investigation goes into the operations log, which is the record.

### 11.6.3 The ticket lifecycle
- BEFORE: The states that matter most are the last two. A ticket is not closed when the spacecraft is recovered; it is closed when the corrective action has been implemented and verified, or when the anomaly review board has formally accepted that no action is needed.
- AFTER: The last two states carry the most weight. A ticket stays open after the spacecraft is recovered, and is closed only when the corrective action has been implemented and verified, or when the anomaly review board has formally accepted that no action is needed.

### 11.6.4 Review boards
- BEFORE: In a small mission the board may be three people meeting weekly; what matters is that it exists, that it sees every orange and red anomaly and a sample of the rest, and that its decisions are recorded on the ticket.
- AFTER: In a small mission the board may be three people meeting weekly, provided that it exists, sees every orange and red anomaly and a sample of the rest, and records its decisions on the ticket.

### 11.6.5 Recurring anomalies
- BEFORE: A ground-segment anomaly that appears at the same station every few weeks is a booking problem, not a series of coincidences.
- AFTER: A ground-segment anomaly that appears at the same station every few weeks is more likely a booking problem than a series of coincidences.

### 11.7.3 Practice for a small team
- BEFORE: A small mission does not need a database. It needs a habit:
- AFTER: A small mission can do without a database if it keeps the following habits:
