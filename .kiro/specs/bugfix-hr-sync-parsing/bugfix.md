# Bugfix Requirements: HR message sync moves cards backwards and misreads dates

Status: fixed 3 Dec 2026. Written after the fix, from the reproduced defects.

## Current Behavior (Defect)
1.1 WHEN a message contains no stage keyword ("terima kasih telah melamar") THEN the system labels it INTERVIEW.
1.2 WHEN an HR message matches a card THEN the system overwrites the card's stage, so an OFFER card can become INTERVIEW.
1.3 WHEN the card's company is the placeholder "Perusahaan", or a name is a prefix of another ("PT ABC" in "PT ABCD") THEN the message attaches to the wrong card.
1.4 WHEN a message holds an ISO send date and a written interview date THEN the system keeps the send date.
1.5 WHEN a message has "IPK minimal 3.50" or "15.06.2026" THEN the system reads 03:50 or a wrong time; "31 Februari" is stored as a date; "besok" and "lusa" are ignored; WITA and WIT are recorded as WIB.
1.6 WHEN a message links to `evil-zoom.us` THEN the system stores it as a Zoom link, and a Meet link without `https://` is missed.
1.7 WHEN a message says "lamaran Anda sudah diterima" THEN the system reads an OFFER.

## Expected Behavior (Correct)
2.1 WHEN no stage keyword matches THEN the system SHALL keep the stage unchanged.
2.2 WHEN a message matches a card THEN the system SHALL move the card forward only (`next_status`); a rejection always applies; a rejected card reopens only for an interview or offer.
2.3 WHEN matching a company THEN the system SHALL compare whole names and ignore placeholder names.
2.4 WHEN several dates appear THEN the system SHALL prefer the written date, accept `DD/MM/YYYY`, `DD.MM.YYYY`, English month names, `besok` and `lusa`, drop impossible dates, and roll a past date without a year to next year.
2.5 WHEN reading a time THEN the system SHALL require "pukul", "jam" or "at" before it, or a zone or AM/PM after it, and keep the WIB, WITA or WIT zone.
2.6 WHEN reading a meeting link THEN the system SHALL accept only the real Meet, Zoom and Teams domains and add `https://` when missing.

## Unchanged Behavior (Regression Prevention)
3.1 WHEN a message holds a clear interview invitation with date, time and link THEN the system SHALL CONTINUE TO set INTERVIEW, the schedule and the link.
3.2 WHEN no card matches THEN the system SHALL CONTINUE TO create a new card.
3.3 WHEN a message only asks screening questions THEN the system SHALL CONTINUE TO downgrade it to SCREENING.
