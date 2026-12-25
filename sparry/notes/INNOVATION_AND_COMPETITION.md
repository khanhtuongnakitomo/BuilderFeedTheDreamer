# Sparry: Innovation and Competition

> **Draft for team review.** 24/12/2026. VNPT AI Hackathon 2026, Track 1 (The Dreamer), Team Doomer.
> **Basis:** public pages read on 24/12/2026. No competitor was tested hands-on. "Not found" means we did not see the feature on the pages we read, not that it does not exist.
> **Status of Sparry:** a design. Nothing has been built or tested yet.
> Product direction: [PROJECT_BRIEF.md](PROJECT_BRIEF.md). Technical detail: [AI_METHODOLOGY_AND_ARCHITECTURE.md](AI_METHODOLOGY_AND_ARCHITECTURE.md).

**Sparry finds out how a student misunderstands, helps them fix it, then lets the lecturer verify it.**

## 1. The gap

Students can now submit working code without understanding it.

- In a 2021 study of an introductory programming course, one third of students struggled to explain their own code [1].
- In a 2026 study at Bar-Ilan University, oral exam scores showed no correlation with code quality (ρ = −0.073) but did correlate with GPA (ρ = 0.419) [2].

Submitted code alone is therefore weak evidence of understanding.

## 2. Current solutions

| Group | Examples | Strength | What is missing |
|---|---|---|---|
| Memory and practice | Quizizz, Quizlet, MochiVocab, Duolingo | Engaging, effective for recall | Do not question a student's own code |
| AI speaking | ELSA Speak | Natural spoken practice | Language skills only |
| AI tutors | ChatGPT study mode, Gemini, NotebookLM | Explain and quiz on demand | No lecturer-reviewed assessment found |
| AI oral exams | NYU Viva, Viva Proof, Bar-Ilan study | Adaptive questions, evidence for grading | Do not describe re-teaching or a Vietnamese version |
| Traditional oral exam | Lecturer and student | Trusted, flexible | Takes a lecturer's time for every student |

In our search, we did not find a Vietnamese product that runs AI oral exams on a student's own code.

### Study apps students already use

| App | What it does well | Limit for understanding code | Compared with Sparry |
|---|---|---|---|
| Quizizz, now Wayground [3][4] | 18+ question types, games, class reports. AI grades recorded answers, including Vietnamese | No live follow-up questions found | Better for whole-class quizzes; Sparry goes deeper with each student |
| Quizlet [5] | Turns notes into flashcards and tests, spaced review, Vietnamese interface | Built around recall and practice | Better for memorising; Sparry asks "why" |
| NotebookLM, now Gemini Notebook [6] | Quizzes from uploaded files, with citations | No lecturer review or exam mode found | Better for reading documents; Sparry checks the student's own explanation |
| MochiVocab [7] | "Golden Time" reminds learners just before they forget a word | English vocabulary only | Better for long-term memory |
| ELSA Speak [8] | AI conversation, pronunciation feedback | Judges how someone speaks English, not whether they understand a subject | Closest in feel: both have the learner speak with an AI |
| Duolingo [9] | Games, streaks, daily habit | No programming course listed | Better at keeping learners coming back |

**Demand in Vietnam:** on the Vietnamese App Store, Duolingo has about 801,000 ratings, ELSA Speak 287,000 and MochiVocab 45,000 [7][8][9]. These are ratings, not user counts.

### Example: learning method overriding in Java

This example is illustrative.

| Tool | What the student experiences |
|---|---|
| Quizlet | "What is overriding?" The student recalls a definition |
| Quizizz | The student picks the correct output from four choices |
| NotebookLM | The tool explains overriding from the lecture slides |
| **Sparry** | "In your code, why does line 12 call the child's method? What if you removed it?" Sparry then follows up on the answer |

## 3. Our innovation

### Two main differences

1. **An answer map, not just a score.** Each key idea receives one of seven labels, such as "wrong", "right idea, wrong words" or "words without the idea". Each judgement quotes the student's own answer.
2. **Sureness guides the next step.** Students rate their certainty from 1 to 5. In Learning mode, a confident wrong answer gets a counterexample, and an unsure wrong answer gets a hint. The rating never affects the grade.

### Three supporting design choices

- **Learn, then prove.** Learning mode gives hints, re-teaches and asks again. Assessment mode gives no help.
- **A concept graph.** If a student is stuck, Sparry returns to the concept they need first.
- **AI suggests, the lecturer decides.** Fixed rules choose each step, and the lecturer sets the final score.

## 4. How different is Sparry?

We compared 11 core features with the five closest rivals. **Four of 11 (36%) were not found in any of them**, above the contest's 30% requirement.

| Core feature | NYU Viva [10] | Viva Proof [11] | Bar-Ilan study [2] | ChatGPT study mode [12] | Gemini [6][13] | Sparry (planned) |
|---|---|---|---|---|---|---|
| **Labels the type of misunderstanding** | – | Partly | – | – | – | **Yes** |
| **Sureness steers the next step** | – | – | – | – | – | **Yes** |
| **Concept graph selects the next topic** | – | – | – | – | – | **Yes** |
| **Live Vietnamese oral exam on subject knowledge, reviewed by a lecturer** | – | – | – | – | – | **Yes** |
| Teaching and formal assessment in one tool | Partly | – | – | – | – | Yes |
| Hints, re-teaches, asks again | – | – | – | Yes | Partly | Yes |
| Questions on the student's own work | Partly | Yes | Yes | Partly | Partly | Yes |
| Follow-ups adapt to the answer | Yes | Yes | Yes | Partly | Partly | Yes |
| Lecturer decides, with evidence | Yes | Yes | Partly | – | – | Yes |
| Detects leaving the exam screen | – | Partly | – | – | – | Yes |
| Suggests topics missing from the material | ? | ? | ? | ? | ? | Yes |

**Key:** "–" not found on the pages read. "?" not checked. Bold rows are the four counted as different.

**Notes on the count**
- Viva Proof tags topics as "Solid" or "Shaky". That shows *where* a student is weak, not *how* they misunderstand, so we still count the first row as different.
- We found no exam mode in ChatGPT or Gemini, so neither counts as a lecturer-reviewed Vietnamese oral exam. We did not confirm how well either one speaks Vietnamese.
- NYU Viva offers a practice run, so "teaching and formal assessment in one tool" is not counted.

We do not claim to have invented AI oral exams, certainty ratings or knowledge graphs. **Our innovation is combining them into one loop for Vietnamese programming students.**

## 5. Why students and lecturers would choose Sparry

- **Students** practise the same style of questioning they will face in assessment.
- **Lecturers** receive evidence for each suggested point and keep control of the grade.
- **Sparry complements existing apps.** Students can memorise with Quizlet, read with NotebookLM, then test their understanding with Sparry.

## 6. Limits and proof

The first version covers one topic, Java OOP, and has no games or spaced review. We will test two claims:

| Claim | Test |
|---|---|
| **Assessment:** Sparry's suggested points are reliable | Compare them with two lecturers grading independently |
| **Learning:** Sparry improves real understanding | Check whether students can explain *new* code days later, compared with a group using ChatGPT |

## Sources

All pages were accessed on 24/12/2026. Open each source again before submitting.

1. Lehtinen, Lukkarinen, Haaranen. [Students Struggle to Explain Their Own Program Code](https://arxiv.org/abs/2104.06710). ITiCSE 2021. Abstract read.
2. Sarne, Sagi, Ben Zion. [Explain Your Code: AI-Based Examination at Class Scale](https://arxiv.org/abs/2611.26836v1). arXiv preprint, 2026. Partly read. The authors state that the grades are not validated against human examiners.
3. Wayground. [What is Wayground?](https://help.wayground.com/support/solutions/articles/158000403991-what-is-wayground-)
4. Wayground. [Auto-evaluate open-ended and audio responses with AI](https://help.wayground.com/support/solutions/articles/158000404055-auto-evaluate-open-ended-audio-responses-with-ai)
5. Quizlet. [App Store page](https://apps.apple.com/us/app/quizlet-learn-with-flashcards/id546473125). Quizlet's own website blocked access.
6. Google. [Gemini Notebook for education](https://edu.google.com/ai-notebooklm/)
7. MochiVocab. [Vietnamese App Store page](https://apps.apple.com/vn/app/id1484058499)
8. ELSA Speak. [Vietnamese App Store page](https://apps.apple.com/vn/app/id1083804886)
9. Duolingo. [Vietnamese App Store page](https://apps.apple.com/vn/app/id570060128)
10. NYU Stern. [Viva](https://viva.stern.nyu.edu/)
11. Viva Proof. [Viva](https://www.vivaproof.com/)
12. OpenAI. [Using study mode in ChatGPT](https://help.openai.com/en/articles/11780217-using-study-mode-in-chatgpt)
13. Google. [Guided Learning in Gemini](https://blog.google/products-and-platforms/products/gemini/guided-learning-google-gemini/)
