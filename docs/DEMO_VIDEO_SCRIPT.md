# Karivio Demo Video Script (Kiroween 2026)

Length: 2:37 · 1920×1080 · voice: soft neural English (`en-US-AvaNeural`, rate −6%) · no music.
Everything on screen is the real app (local server on a scratch database) and the real MV3 extension.
The two portal pages in scenes 6–7 are mock pages, labelled as such on screen, so no real listing or
third-party trademark is shown. The candidate "Nadia Putri Rahma" is fictional.

| # | Time | Scene (on screen) | Narration |
|---|------|-------------------|-----------|
| 1 | 0:00 | Title card: JobStreet, LinkedIn, Glints, Google Forms, Excel biodata and WhatsApp chips appear, then merge into the Karivio logo and tagline. | Job hunting in Southeast Asia means juggling JobStreet, LinkedIn, Glints, Google Forms, Excel biodata sheets from HR, and endless WhatsApp messages. Karivio stitches all of them together into one career autopilot. |
| 2 | 0:18 | Landing page `/en`, slow scroll. | Karivio is a web dashboard plus a Chrome and Firefox extension, built for Indonesian job seekers. We apply. You interview. |
| 3 | 0:30 | `/en/register`: typing name, WhatsApp, email, password → dashboard → "Start 7-Day Free Trial". | Signing up takes seconds, with no credit card. Every new account gets a seven day free trial, tied to one WhatsApp number, so it can't be farmed. |
| 4 | 0:41 | Profile tab: upload a PDF CV → profile filled → Work Experience section. | Upload the CV you already have, as a PDF or Word file. Karivio reads it and fills in your whole profile: experience, education, and skills. |
| 5 | 0:54 | CV Builder: job description → tailor → ATS score before/after, live A4 preview → "Download ATS PDF". | Paste a job description, and Karivio tailors your CV to it, shows your ATS match score before and after, and exports a clean, ATS friendly PDF. |
| 6 | 1:07 | Extension on a job post (mock): match pill "Red Flag • 98%", card lists the recruitment fee and commission-only red flags and matched skills. | In the browser, the extension sits quietly on every job post. It shows a live match score, and warns you about red flags, like recruitment fees or commission only pay. |
| 7 | 1:21 | Extension on an ATS form (mock Greenhouse): one click fills name, email, phone, city, LinkedIn, school, salary and the on-site question. | On an application form, one click fills every field from your profile. You review before anything is sent, and per portal daily caps keep your accounts safe. |
| 8 | 1:34 | Excel HR tab: "Try sample template" → 18 columns filled → download button. | Many Indonesian companies still send an Excel biodata form. Karivio fills it in for you, and hands back the finished file. |
| 9 | 1:44 | HR Reply & Sync: paste an Indonesian WhatsApp invite → date, time and Meet link detected, Kanban updated, reply drafted. | When HR replies on WhatsApp, just paste the message. Karivio finds the interview date, time, and Google Meet link, moves the job to Interview, and drafts answers to their questions from your profile. |
| 10 | 1:59 | Kanban board: the synced job now sits in Interview with 15 Dec; then the interview calendar. | Every application lives on one board, from applied to offer, with interviews on a calendar. |
| 11 | 2:08 | Cover letter (Gemini) for the same job, in English. | With Gemini, you can also write a cover letter for each job, and practice interview questions with the STAR method. |
| 12 | 2:16 | "Built with Kiro" card: specs, steering, hooks from `.kiro/`; end card with tagline, repo URL, MIT, 629 tests. | We built Karivio with Kiro. Specs turned the idea into requirements, design, and tasks. Steering files carried our security and design rules into every session. And hooks run syntax and secret checks on every save. Karivio. We apply. You interview. |

## How it was produced

1. Narration per scene with `edge-tts` (word timings drive the title-card animations).
2. Playwright drives Chromium with the extension loaded; frames come from the CDP screencast (JPEG q92, 1920×1080).
3. ffmpeg cuts each scene to its narration length (+0.6 s lead-in, +0.9 s tail), adds the voice, joins the scenes, and normalises loudness to −16 LUFS.

Recording this video surfaced four bugs, fixed in the same commit: encrypted contact data printed on the
tailored CV and its PDF, a crash after CV import (`loadProfile is not defined`), a missing gender written as
"Laki-laki" in Excel forms (and "Pria" read as female), and the HR reply treating "Mohon dibantu isi data
berikut:" as a question.
