# Karivio Demo Video Script (Kiroween 2026)

Length: 2:50 · 1920×1080 · voice: soft neural English (`en-US-AvaNeural`, rate −6%) · no music.
Everything on screen is the real app (local server on a scratch database) and the real MV3 extension, as
downloaded from `/download/extension`. The two portal pages in scenes 7–8 are mock pages, labelled as such
on screen, so no real listing or third-party trademark is shown. The candidate "Nadia Putri Rahma" is
fictional and on the Platinum plan.

| # | Scene (on screen) | Narration |
|---|-------------------|-----------|
| 1 | Title card: JobStreet, LinkedIn, Glints, Google Forms, Excel biodata and WhatsApp chips appear, then merge into the Karivio logo and tagline. | Job hunting in Southeast Asia means juggling JobStreet, LinkedIn, Glints, Google Forms, Excel biodata sheets from HR, and endless WhatsApp messages. Karivio stitches all of them together into one career autopilot. |
| 2 | Landing page `/en`, slow scroll. | Karivio is a web dashboard plus a Chrome and Firefox extension, built for Indonesian job seekers. We apply. You interview. |
| 3 | `/en/register`: typing name, WhatsApp, email, password → lands on `/en/welcome`. | Signing up takes seconds, with no credit card. Every new account can start a seven day free trial, tied to one WhatsApp number, so it can't be farmed. |
| 4 | `/en/welcome`: create the PIN, upload a PDF CV → 9 personal fields, 2 jobs, 1 education, 10 skills → open the dashboard. | First, set a private PIN. Your phone number, email and ID numbers are encrypted with it. Then upload the CV you already have. Karivio reads your experience, education and skills, and builds a clean, ATS friendly PDF. |
| 5 | CV Builder: job description → tailor → ATS score, live A4 preview → "Download ATS PDF". | Paste a job description, and Karivio tailors your CV to it, shows your ATS match score before and after, and exports a clean, ATS friendly PDF. |
| 6 | Dashboard shows "Extension signed in to your account", then the side panel opens already signed in. | Install the Chrome or Firefox extension, open your dashboard, and it signs in by itself. No second login. |
| 7 | Extension on a job post (mock): match pill "Red Flag", card lists the recruitment fee and commission-only red flags and matched skills. | On every job post, the extension shows a live match score, and warns you about red flags, like recruitment fees or commission only pay. |
| 8 | Extension on an ATS form (mock Greenhouse): one click fills name, email, phone, city, LinkedIn, school, salary and the on-site question. | On an application form, one click fills every field from your profile. You review before anything is sent, and per portal daily caps keep your accounts safe. |
| 9 | Excel HR tab: "Try the sample template" → 17 columns filled → download button. | Many Indonesian companies still send an Excel biodata form. Karivio fills it in for you, and hands back the finished file. |
| 10 | HR Reply & Sync: paste an Indonesian WhatsApp invite → date, time and Meet link detected, Kanban updated, reply drafted. | When HR replies on WhatsApp, just paste the message. Karivio finds the interview date, time, and Google Meet link, moves the job to Interview, and drafts answers to their questions from your profile. |
| 11 | Kanban board: the synced job sits in Interview with 15 Dec; then the interview calendar. | Every application lives on one board, from applied to offer, with interviews on a calendar. |
| 12 | Cover letter (Gemini) for the same job, in English. | With Gemini, you can also write a cover letter for each job, and practice interview questions with the STAR method. |
| 13 | "Built with Kiro" card: specs, steering, hooks from `.kiro/`; end card with tagline, repo URL, MIT, test count. | We built Karivio with Kiro. Specs turned the idea into requirements, design, and tasks. Steering files carried our security and design rules into every session. And hooks run syntax and secret checks on every save. Karivio. We apply. You interview. |

## How it was produced

1. Narration per scene with `edge-tts` (word timings drive the title-card animations).
2. Playwright drives Chromium with the downloaded extension loaded; frames come from the CDP screencast (JPEG q92, 1920×1080).
3. ffmpeg cuts each scene to its narration length (+0.6 s lead-in, +0.9 s tail), adds the voice, joins the scenes, and normalises loudness to −16 LUFS.

Recording surfaced bugs that were fixed along the way: encrypted contact data printed on the tailored CV and
its PDF, a crash after CV import, a missing gender written as "Laki-laki" in Excel forms, the HR reply treating
a lead-in line as a question, the extension's duplicate check never reaching the server, and the CV reader
losing work experience when Gemini was rate limited (the fallback models now include ones the key can still
use, and structured extraction asks for JSON output).
