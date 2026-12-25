# Sparry: Tasks To Be Done

> **Round 1 deadline: 26/12/2026** (closing time not stated on the contest page).
> **Submit:** proposal as docx, slide, in Vietnamese and English.
> **Product direction:** see [PROJECT_BRIEF.md](PROJECT_BRIEF.md) (v0.3).
> **Rules:** https://vnptai.io/sovereign-intelligence-now
> Last updated: 24/12/2026

## Overview

| # | Task | Main question | Points | Status |
|---|---|---|---|---|
| 1 | Innovation & Competition | Who already does this, and how are we different? | 10 | Not started |
| 2 | System Architecture | What is the system made of, and which APIs does it use? | 5, plus part of 20* | Not started |
| 3 | AI Methodology | How does the AI ask, judge and re-teach? | Rest of the 20* | Not started |
| 4 | MVP & Evaluation | What do we demo, and how do we prove the AI works? | 10 | Not started |

\* Criteria 4.1 and 4.2 (why AI, AI methods and technology) are worth 20 points together, shared by tasks 2 and 3.

**Total: 45 of 100 points.**

---

## 1. Innovation & Competition

**Research**
- [ ] Learning tools: ChatGPT, Gemini, NotebookLM. Do they quiz students on their own code, re-teach, then ask again?
- [ ] Oral assessment tools: Viva (NYU), Vivaproof, Socratic Mind, DTU AI Exam Hub
- [ ] Closest study: "Explain Your Code", Bar-Ilan University (arXiv:2611.26836)
- [ ] Traditional way: lecturer-led oral exams

**Write**
- [ ] Comparison table: strengths, limits, gap
- [ ] 1–2 key differences, each with evidence
- [ ] Count of core features that differ (the rules ask for at least 30%, or proof that no similar product exists)

**Done when:** every claim about a competitor has a source we opened ourselves.

---

## 2. System Architecture

**Research**
- [ ] SmartVoice: streaming, latency, accuracy on Vietnamese mixed with code terms
- [ ] SmartReader: lecture PDFs and slides
- [ ] SmartBot: can we send our own prompts and control follow-up questions?
- [ ] Outside LLM, if SmartBot is not enough
- [ ] Quotas, concurrent calls and cost
- [ ] Fullscreen lock: what a browser can detect and block

**Write**
- [ ] Architecture diagram: components and where the AI fits
- [ ] Data flow for Learning mode and Assessment mode
- [ ] Technology table: tool, reason, known limit
- [ ] Camera shown as "coming soon", outside the MVP

**Done when:** every step in the flow has one chosen tool, a reason and a known limit.

---

## 3. AI Methodology

How the AI thinks: pick a code segment, ask, judge the answer, choose the next step, conclude.

**Research**
- [ ] Why AI: what fixed questions or a rule-based quiz cannot do
- [ ] How to pick code segments and ground questions in course material
- [ ] How to judge a free-form answer against expected points
- [ ] Learning science: self-explanation, Socratic questioning, scaffolding

**Write**
- [ ] Loop diagram: ask, judge, go deeper / hint / re-teach, ask again
- [ ] One worked example using real code
- [ ] Rules for the three levels: explains it alone, needs hints, not yet understood
- [ ] Differences between Learning mode and Assessment mode
- [ ] What happens when the AI is unsure or wrong

**Done when:** the loop fits on one page and we can defend each step.

---

## 4. MVP & Evaluation

"Evaluation" here means **testing the quality of our AI**, not grading students.

**Decide: MVP**
- [ ] One course, one programming language, one demo scenario
- [ ] What is in and what is out
- [ ] What the team can build between 29/12 (Top 20 announced) and 02/01/2027 (Round 2 closes)

**Research: Evaluation**
- [ ] Judging quality: agreement between the AI and lecturers
- [ ] Speech quality: word error rate, especially on code terms
- [ ] Question quality: share of questions lecturers accept
- [ ] Learning effect: can students explain new code a few days later?

**Write**
- [ ] MVP scope table and expected outputs
- [ ] 3–4 metrics, each with a test method and a target

**Done when:** there is one start-to-finish demo scenario and every metric has a target.

---

## Suggested order

1. **Innovation & Competition**
2. **System Architecture**: confirm the APIs first, because they limit what the AI can do
3. **AI Methodology**
4. **MVP & Evaluation**
5. Translate the finished sections into the second language

## Check with the team or organizers

- [ ] Does the team agree with the new direction in the brief?
- [ ] Is the team registered? Members cannot change after confirmation.
- [ ] Who edits and sends the survey, so the proposal has real data?
- [ ] Ask [address removed]: closing time, docx and slides or only one, two files or one bilingual file
