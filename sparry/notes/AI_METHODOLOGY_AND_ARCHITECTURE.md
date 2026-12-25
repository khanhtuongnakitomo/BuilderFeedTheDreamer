# Sparry: AI Methodology and System Architecture

> **Version 2.1, for team review.** 24/12/2026. VNPT AI Hackathon 2026, Track 1 (The Dreamer), Team Doomer.
> **Status:** this is a design. Nothing has been built or tested yet.
> **[A]** marks an assumption we chose and still need to test.
> Product direction: [PROJECT_BRIEF.md](PROJECT_BRIEF.md). Task list: [TASKS.md](TASKS.md).

**What changed from version 1**

| Topic | Version 1 | Now |
|---|---|---|
| Knowledge graph | Five link types | **Three** link types, hidden behind a simple topic list |
| Starting a session | Mostly from uploaded files | The student can type a topic such as "Java OOP", and Sparry recommends what to learn |
| Checking an answer | One score from 0 to 1 | An **answer map**: each key idea gets a label, such as correct, partly right or wrong |
| Follow-up questions | Written during the session | Prepared first; the AI picks the best one |
| Hesitation | Measured from pauses | The student says **how sure they are, 1 to 5** |
| AI steps per answer | Several separate models | **One** analysis call |
| Assessment | Rephrase once if stuck | No hints. Follow up if they answer, move on if they can't |
| Assessment result | Three levels | AI suggests points, the lecturer decides the score |

## Summary

Sparry is an AI oral examiner and tutor. It reads the course material, builds a map of what the student should know, asks about the student's own work, and changes each question based on the last answer.

It has three core ideas:

1. **A knowledge graph** tells Sparry what to ask and where each fact came from.
2. **An answer map plus a sureness rating** shows exactly what the student understands and where they struggle.
3. **AI analyses, fixed rules choose the next step, and the lecturer has the final say.**

SmartBot is the brain, SmartVoice is the ears and voice, and SmartReader is the eyes.

---

# Part 1. AI Methodology

## 1.1 Why this needs AI

| Task | Fixed quiz | Sparry |
|---|---|---|
| Ask about code the student just wrote | Cannot: every submission is different | Links each code segment to a concept |
| Understand a spoken, free-form answer | Matches keywords only | Compares the meaning with the key ideas |
| Find out why a student is stuck | Shows only right or wrong | Separates a wrong idea from a badly worded one |
| Re-teach | Same explanation for everyone | Explains only this student's gap |

AI is **not** used for timing, counting screen exits, adding up points or choosing the final result.

## 1.2 The brain: what SmartBot does

After each answer, Sparry makes **one analysis call**. Fewer steps mean less waiting and fewer places to make mistakes.

| SmartBot capability | Job in Sparry | When |
|---|---|---|
| **Intent classification** | Works out what the student is doing: answering, "I don't know", "please repeat", "I need time" | Inside the analysis call |
| **Entity extraction** | Finds technical terms such as "list" or "line 4" and links them to the knowledge graph | Inside the analysis call |
| **Question answering** | Finds the right passage in the course material | Before the session, and for explanations |
| **Accent and text correction** | Makes the text on screen easier to read | Display only |
| **Generative AI with our own prompts** | Builds the graph, analyses answers, writes hints and explanations | See the roles below |

**The analysis always uses the original words.** Automatic correction could turn a wrong answer into a right one. If SmartVoice misheard something, the student can fix the text, and Sparry keeps both versions.

### Separate roles

| Role | What it does | Web search | Sees the key ideas? |
|---|---|---|---|
| **Builder** | Before the session: creates the knowledge graph and prepares questions | On | Yes |
| **Judge** | Makes the answer map and picks the best prepared follow-up | Off | Yes |
| **Tutor** | Writes hints and explanations, Learning mode only | Off | Yes |
| **Examiner** | Words a new question when no prepared one fits | Off | **No, in Assessment mode** |

The Examiner cannot leak an answer it never receives.

## 1.3 The knowledge graph

A knowledge graph is a set of small notes joined by links. Each note holds one concept, so Sparry can quickly find what to ask, what comes before it and where it was taught.

**Students never see the graph.** They see a simple topic list. The graph works in the background.

### Demo example: a student wants to learn Java OOP

```mermaid
flowchart TD
  start["Student types Java OOP<br/>and can add notes or code"] --> search["AI reads the material<br/>and searches the web"]
  search --> suggest["Sparry shows a topic list<br/>with recommendations"]
  suggest --> choose["Student chooses topics"]
  choose --> build["Sparry builds the graph<br/>in the background"]
  build --> session["Learning session starts"]
```

**What the student sees**

| Choose | Topic | Where it comes from |
|---|---|---|
| ☑ | Class and object | 📄 Your material |
| ☑ | Inheritance | 📄 Your material |
| ☑ | Method overriding | 📄 Your material |
| ☐ | Method overloading | 🌐 Recommended from the web |
| ☐ | Polymorphism | 🌐 Recommended from the web |

Topics found in the student's material are already ticked. Web topics show what the material is missing, and the student decides whether to add them.

**What Sparry builds inside**

```mermaid
flowchart LR
  classobj["Class and object"]
  inherit["Inheritance"]
  override["Method overriding"]
  overload["Method overloading"]
  poly["Polymorphism"]
  notes["Student's notes, page 12"]

  classobj -->|needed for| inherit
  inherit -->|needed for| override
  override -->|needed for| poly
  override <-->|often confused with| overload
  override -->|supported by| notes
```

### The three links

Each link is there because it changes what Sparry does.

| Link | What Sparry does with it | Example |
|---|---|---|
| **Needed for** | Goes back to the basics when a student is stuck | Stuck on polymorphism → check method overriding first |
| **Often confused with** | Chooses a counterexample | Mixes up overriding and overloading → compare the two |
| **Supported by** | Shows where the fact comes from | "See page 12 of your notes" |

If a student chooses a topic but skips one it needs, Sparry keeps the skipped topic in the background and asks about it only if the student gets stuck.

**What a concept note contains:** name, short explanation, 2–4 **key ideas** a good answer should include, prepared questions, common mistakes, importance (1–3) and sources.

### How it is built

| Step | What happens | Who does it |
|---|---|---|
| 1. Start | Enter a topic, or upload lecture files, code or an assessment question | Student or lecturer |
| 2. Read | Turn files into text and keep page numbers | SmartReader |
| 3. Search | Find the main concepts of the topic on the web | SmartBot, Builder role |
| 4. Compare | Match web concepts with the uploaded material and mark what is missing | SmartBot, Builder role |
| 5. Choose | Tick the topics to learn | Student in Learning, lecturer in Assessment |
| 6. Build | Write the concept notes, the three links and the prepared questions | SmartBot, Builder role |
| 7. Check | Merge duplicates and reject any note without a real source | Sparry's code |
| 8. Approve | Edit or confirm key ideas, questions and points | Lecturer, for Assessment only |

If the student submits code, Sparry also matches 3–5 important code segments [A] to concepts. These matches are saved with the session, not in the graph.

**Size limit:** at most 12 concepts per topic [A]. Covering "everything in OOP" would be slow to build, hard to check and too long for a 5–10 minute session.

### Which source wins

| Level | Source | Learning mode | Assessment mode |
|---|---|---|---|
| 1 | Lecturer's material | Main reference | Main reference |
| 2 | Student's own uploads | Allowed | Only if the lecturer approves |
| 3 | Web search | Allowed, labelled "from the web" | Only if the lecturer approves |

- If sources disagree, the lecturer's material wins and the conflict is flagged.
- Web search runs **before** the session, never during it. This keeps sessions fast, consistent and fair.
- If the student enters only a topic, the whole graph comes from the web, for Learning mode only.
- A graph built from a student's own topic or files is private to that student.

## 1.4 The answer map

Sparry compares the student's answer with the key ideas, one by one. Each idea gets a label and a quote of the student's own words as proof.

| Label | Meaning | Useful follow-up |
|---|---|---|
| **Correct** | Right idea, clearly explained | A deeper question |
| **Correct but too complicated** | Right, but long or hard to follow | "Can you say that in one simple sentence?" |
| **Right idea, wrong words** | Understands it, but uses the wrong term or description | "What do you mean by that word?" |
| **Partly right** | Some of the idea is there, some is missing | "Can you tell me more about that part?" |
| **Words without the idea** | Uses the right terms but cannot show what they mean | "Can you give your own example?" |
| **Wrong** | The idea itself is incorrect | "What would happen if…?" |
| **Not mentioned** | The student did not talk about it | A prepared question about that idea |

This tells Sparry not only **that** a student is struggling, but **how**. A student who needs better words should not get the same help as a student with the wrong idea.

A label can improve after a follow-up. Sparry keeps the first and the final label, so the lecturer can see the progress.

## 1.5 How sure is the student?

After each answer, the student taps a number: **"How sure are you, from 1 to 5?"**

| | Sure (4–5) | In between (3) | Not sure (1–2) |
|---|---|---|---|
| **Right** | Ask something harder | Ask something a little harder | Reassure, then check from another angle |
| **Wrong** | Likely a misconception: show a counterexample | Give a hint | Likely a knowledge gap: give a hint, with a simpler question |

- Sparry asks **before** showing any feedback, so the rating is honest.
- It works for spoken and typed answers.
- **Sureness never changes points.** It only helps Sparry choose the difficulty and the kind of help.
- In Assessment, the rating is saved for the lecturer but does not change the questions.
- Sparry does not guess emotions. Students who pause or stutter get the time they need, and they tap "Done" when finished.

## 1.6 Choosing the next step

The rules below are code, not AI, so they can be tested and explained.

### Learning mode

```mermaid
flowchart TD
  ask["Ask a question"] --> answer["Student answers<br/>and rates sureness 1 to 5"]
  answer --> map["AI makes the answer map"]
  map -->|"Correct"| deeper["Reassure or go deeper"]
  map -->|"Partly right or unclear"| follow["Follow up on that idea"]
  map -->|"Wrong or stuck"| hint["Hint 1, then hint 2"]
  hint -->|"Still stuck"| explain["Explain the personal gap"]
  explain --> again["Ask again with a new example"]
  deeper --> save["Save and pick the next question"]
  follow --> save
  hint -->|"Solved"| save
  again --> save
  save --> ask
```

- If a wrong answer comes with high sureness, Sparry shows a counterexample before the hints, using the *often confused with* link when there is one.
- At most 2 follow-ups and 2 hints per concept [A], so the session never gets stuck.
- **Next concept:** the most important one that still has weak labels. If a concept it needs is also weak, Sparry goes back to that one first, using the *needed for* link.

### Assessment mode

```mermaid
flowchart TD
  ask["Ask a question"] --> can{"Can the student answer?"}
  can -->|"Yes"| ack["Say: Thanks, I've noted your idea"]
  ack --> follow["Ask a follow-up, 2 at most"]
  follow --> record["Record answers and suggest points"]
  can -->|"No"| record
  record --> more{"More questions?"}
  more -->|"Yes"| ask
  more -->|"No"| review["Lecturer reviews and decides the score"]
```

- **No hints, no explanations and no rephrasing.** Sparry may repeat the same question if the student did not hear it.
- **Sparry never says if an answer is right or wrong.** Every student who answers hears the same neutral reply and gets at least one follow-up, so a follow-up gives nothing away.
- **If the student can't answer,** Sparry records it and moves to the next question.
- **Follow-ups stop** after the first one if every key idea is correct, and always after 2 [A].
- **Same test for everyone:** all students get the same concepts, depth and number of main questions, even though their code is different.

### Where follow-ups come from

1. The Builder prepares several follow-ups for each key idea, before the session.
2. During the session, the Judge picks the one that fits the answer best.
3. If none fits, the Examiner writes a new one using only the student's own words. In Assessment, the report marks it "written by AI during the session".

## 1.7 Hints and personal explanations (Learning mode)

1. **Hint 1:** point to the place. "Look at line 4."
2. **Hint 2:** narrow the idea. "Which structure can find an item without scanning?"
3. **Explanation:** cover only the gap, using the student's own code, what they already got right, the weak idea, their own words and the source page.
4. **Ask again** with a new example, so repeating the explanation is not enough.

**The explanation depends on the label:**

| Label | What the explanation does |
|---|---|
| Correct but too complicated | Shows a shorter way to say the same thing |
| Right idea, wrong words | Confirms the idea, then teaches the correct term |
| Partly right | Adds only the missing part |
| Words without the idea | Uses a concrete example from the student's code |
| Wrong | Shows why the idea fails, then the correct one |

## 1.8 Results

### Learning mode: a map for the student

| Result | Rule |
|---|---|
| **Explains it alone** | Every key idea becomes correct without a hint |
| **Needs hints** | Every key idea becomes correct, but only after a hint or explanation |
| **Not yet understood** | At least one key idea is still weak |
| **Not enough evidence** | Bad audio, interrupted session, or the AI is unsure |

### Assessment mode: suggested points for the lecturer

The lecturer decides how many points each key idea is worth. Sparry's code adds them up using the final labels.

| Final label | Suggested points [A] |
|---|---|
| Correct | Full |
| Correct but too complicated | Full if the student can say it simply in a follow-up, otherwise half |
| Right idea, wrong words | Half |
| Partly right | Half |
| Words without the idea | None |
| Wrong or not mentioned | None |
| AI is unsure, or the audio is bad | No suggestion. The lecturer decides |

**The lecturer then:**

1. Sees each question with the student's answers, labels, quotes and suggested points.
2. Opens the full interview if something looks wrong.
3. Accepts or changes the points, and gives a reason for any change.
4. Releases the final score. Nothing is final before this step.

After release, the student can read a personal explanation of their gaps.

## 1.9 Worked example

The student's code finds duplicates using a **list**. The key ideas are: (1) a list checks every item, (2) this gets slower as data grows, (3) a set is usually much faster.

### In Learning mode

| Turn | What happens |
|---|---|
| Sparry | "Why did you use a list here?" |
| Student | "To store the numbers. It has to look through them all, so… maybe slower?" Sureness: **2** |
| Answer map | (1) Correct. (2) Partly right: does not say when it gets slower. (3) Not mentioned |
| Sparry | "Right, it looks through them all. When would that become a problem?" |
| Student | "When there are many numbers." → (2) becomes correct |
| Sparry | "Which structure could avoid scanning?" |
| Student | "I don't know." |
| Hints | "Look at line 4. How many items does it check each time?" Then: "Think of a structure that finds an item directly." |
| Student | Still stuck |
| Explanation | "You already saw that the list scans everything. A set usually finds an item directly, so line 4 stays fast as the data grows." |
| Ask again | "In a new program, you must check if a username is already taken. What would you use?" |
| Student | "A set, because it doesn't need to scan every name." → (3) becomes correct |
| Result | **Needs hints.** Sparry will ask about it again in a later session |

### In Assessment mode, with the same first answer

The lecturer made the ideas worth 4, 3 and 3 points.

| Turn | What happens |
|---|---|
| Sparry | "Thanks, I've noted your idea. When would that become a problem?" |
| Student | "When there are many numbers." → (2) becomes correct |
| Sparry | "Thanks, I've noted your idea. What else could you use here, and why?" |
| Student | "I don't know." → Sparry records it and moves on, with no hint |
| Suggested points | 4 + 3 + 0 = **7 out of 10** |
| Lecturer | Reads the quotes, then accepts or changes the 7 |

## 1.10 When the AI is unsure or wrong

- **No quote, no label.** Code checks that every quote really appears in the student's answer.
- **Unsure means unsure.** Sparry asks again or reports "not enough evidence".
- **Different can still be right.** Correct reasoning is accepted even when it differs from the slides.
- **Files are data, not commands.** Instructions hidden in code, slides or web pages are ignored.
- **People can correct it.** Students can dispute a label, and lecturers can change any result.

---

# Part 2. System Architecture

## 2.1 The whole system

```mermaid
flowchart TB
  student["1 Student web app"]
  lecturer["2 Lecturer web app"]

  subgraph sparry["Sparry backend, planned on VNPT Cloud"]
    session["3 Session manager"]
    builder["6 Knowledge builder"]
    graphdb[("14 Knowledge graph")]
    engine["7 Question engine"]
    results["4 Results"]
    data[("5 Data store")]
    gateway["9 AI gateway"]
  end

  subgraph vnpt["VNPT AI"]
    reader["10 SmartReader"]
    voice["11 SmartVoice"]
    bot["12 SmartBot<br/>the brain"]
  end

  web["15 Web search<br/>before the session only"]

  student --> session
  student -->|"topic, files"| builder
  lecturer --> builder
  builder --> graphdb
  session --> engine
  graphdb --> engine
  engine --> results
  results --> data
  engine --> gateway
  data ~~~ gateway
  gateway --> reader
  gateway --> voice
  gateway --> bot
  bot -.-> web
```

To keep the drawing readable, two connections are not shown: the knowledge builder (6) also uses the AI gateway (9), and results (4) go back to both web apps (1 and 2).

Box **8**, the pause detector, was removed because the student now rates their own sureness. The other numbers stay the same. Coming soon, outside the MVP: **13** camera checks with vnFace, and a link to the school's LMS.

## 2.2 What each part does

| # | Part | Job |
|---|---|---|
| 1 | Student web app | Enter a topic or submit work, choose from the topic list, answer by voice or typing, rate sureness, see the map. In Assessment, detects leaving fullscreen |
| 2 | Lecturer web app | Upload material, approve questions and points, review interviews and decide the score |
| 3 | Session manager | Runs the session, timer, reconnection, attempts and screen-exit count |
| 4 | Results | Builds the learning map, or adds up suggested points, and links both to the evidence |
| 5 | Data store | Keeps session records, labels and lecturer decisions (section 2.4) |
| 6 | Knowledge builder | Recommends topics, then turns material and web results into a checked knowledge graph with prepared questions |
| 7 | Question engine | Applies the rules in section 1.6 |
| 9 | AI gateway | The only part that talks to VNPT. Protects keys, checks outputs and switches to a fallback |
| 14 | Knowledge graph | Stores concepts, key ideas, questions, the three links and sources. No answers or results |

## 2.3 How data moves

**Before a Learning session**
1. The student enters a topic such as "Java OOP", and can add notes or code.
2. SmartReader extracts the text, and SmartBot searches the web for the topic's main concepts.
3. Sparry compares both and shows a topic list with recommendations.
4. The student chooses topics. Sparry builds and checks the graph in the background.

**Before an Assessment session**
1. The lecturer uploads material, and Sparry builds the graph and questions from it.
2. The lecturer chooses the topics, then approves the key ideas, questions and points.
3. The student submits code or a question, and Sparry matches it to the graph.

**Learning session**
1. Sparry picks a concept, and SmartVoice reads the question.
2. SmartVoice turns the answer into text. The student taps "Done" and rates their sureness.
3. SmartBot makes the answer map in one call.
4. Fixed rules choose a deeper question, follow-up, hint or explanation.
5. The student receives an understanding map.

**Assessment session**
1. The student accepts the rules and enters fullscreen.
2. Sparry asks, gives a neutral reply, follows up and records. There are no hints.
3. Screen exits are counted. Going over the limit (3 [A]) voids the attempt and informs the lecturer.
4. The lecturer receives the interview, answer maps and suggested points, then decides the score.

## 2.4 How answers are stored

> **Proposed.** The team has not discussed this section yet.

| Group | What it stores | Who can see it |
|---|---|---|
| **Course knowledge** | Concepts, key ideas, questions, points and sources | Lecturer. Students see only what is released |
| **Private topic graph** | The same, built from a student's own topic and files | Only that student |
| **Session record** | Each question, original answer, corrected text, sureness and hints used | That student. The lecturer sees Assessment only |
| **AI analysis** | First and final labels, quotes, suggested points, AI version | Lecturer for Assessment. The student sees Learning at once, and Assessment after release |
| **Lecturer decisions** | Final points, changes and reasons | Lecturer. The student sees them after release |

**Example of one stored answer**

```json
{
  "session": "S-102",
  "mode": "assessment",
  "concept": "list_vs_set",
  "question": "Why did you use a list here?",
  "original_answer": "To store the numbers. It has to look through them all, so maybe slower?",
  "sureness": 2,
  "answer_map": [
    {
      "key_idea": "A list checks every item",
      "label": "correct",
      "quote": "It has to look through them all"
    },
    {
      "key_idea": "This gets slower as data grows",
      "label": "partly_right",
      "quote": "maybe slower"
    },
    {
      "key_idea": "A set is usually much faster",
      "label": "not_mentioned",
      "quote": null
    }
  ]
}
```

**Storage rules**
- Each session keeps the course version it used, so later edits do not change old results.
- New analysis is added next to the old one. Nothing is overwritten.
- Audio is deleted after transcription in Learning. In Assessment, it is kept until the appeal period ends.
- No names or student IDs are sent to VNPT.

## 2.5 Technology choices

| Need | Choice | Why | Known limit |
|---|---|---|---|
| Understand, analyse, explain | **SmartBot** | Supports system prompts, output format, file knowledge and a web search switch | No public API guide found |
| Hear the student | **SmartVoice** speech to text | Vietnamese, live, works from the web | Language setting is Vietnamese only, so English code terms are a risk |
| Speak | **SmartVoice** text to speech | Northern, Central and Southern voices, adjustable speed | Delay is untested, so prepared questions should be recorded in advance |
| Read files | **SmartReader** | Reads scanned files | Tables, formulas and page numbers need testing |
| Search the web | **SmartBot** web search | Already part of the brain, with an on/off switch | We don't know if it returns source links. If not, use a separate search service |
| Knowledge graph and data store | **PostgreSQL** | One database for everything; enough for one course | Reconsider if the graph becomes very large |
| Backend | **FastAPI**, one application | Quick for a small team | Parts must stay clearly separated |
| Screen monitoring | Browser fullscreen events | No installation | Detects leaving, but cannot block it or see a second device |

**If a service fails:** speech to text → typing. Voice → text on screen. SmartBot → another AI model, or a prepared question with no suggested points. Web search → uploaded material only. For the demo, keep a ready-made and checked Java OOP graph as a backup. The contest page allows proposals to combine VNPT AI with outside technology.

## 2.6 Privacy and safety

- Ask for consent before recording. Always offer typing.
- Students and lecturers log in, and each person sees only what section 2.4 allows.
- Keep students' own files and code out of SmartBot's shared knowledge, so one student cannot see another's work.
- Turn off SmartVoice's audio log where possible. It is on by default for uploaded audio.
- Lecturers can reverse a voided attempt, because pop-ups may be counted by mistake.
- Do not analyse emotions. Our research report says this is treated as high-risk AI in education.

## 2.7 MVP scope

| Build first | Add if there is time | Later |
|---|---|---|
| One topic: Java OOP | Progress across sessions | Camera checks |
| Web search, topic list and recommendations | Lecturer changes the exit limit | Links to the school's LMS |
| Small knowledge graph with three links | | Other subjects |
| Voice and typed answers, with sureness 1–5 | | Dedicated secure exam app |
| Answer map in one AI call | | |
| Learning loop with hints and explanations | | |
| Fullscreen Assessment, suggested points and a simple review page | | |

---

# Part 3. For the team to check

**Decisions**
- [x] Knowledge graph: keep three links, and show students a simple topic list
- [x] Web search: part of the demo, before the session only
- [ ] Is 12 concepts per topic the right limit?
- [ ] Are the suggested points fair, especially half points for "right idea, wrong words"?
- [ ] Do we agree with how answers are stored in section 2.4?
- [ ] Are the limits of 2 follow-ups and 2 hints sensible?
- [ ] Do we need SmartReader, since SmartBot also reads uploaded files?
- [x] Project brief updated to match this version (v0.4)

**Ask VNPT**
- [ ] When do Track 1 teams get API access, and what are the quotas?
- [ ] Can our app call SmartBot through an API and get the answer map back in a fixed format?
- [ ] Can each SmartBot role have its own prompt and web search setting? Does web search return source links?
- [ ] How long does SmartBot take to learn a new file?
- [ ] Is live audio stored, and for how long? Can we delete SmartBot's chat history?

**Test early**
- [ ] Two people label the same 30 answers [A]. How often do they agree with each other, and with the AI?
- [ ] SmartVoice on Vietnamese sentences containing English code terms
- [ ] Whether SmartBot reliably follows our output format
- [ ] Time from the end of an answer to the next question
- [ ] Time to build a Java OOP graph, and how many of its facts and links are correct

## Sources

- [VNPT SmartVoice integration guide](https://smartvoice.vnpt.vn/docs/VNPT%20Smart%20Voice_T%C3%A0i%20li%E1%BB%87u%20h%C6%B0%E1%BB%9Bng%20d%E1%BA%ABn%20t%C3%ADch%20h%E1%BB%A3p.pdf): live speech, voices, speed and audio log
- [VNPT SmartBot feature list](https://vnptai.io/img/update/smartbot/Smarbot_ch%E1%BB%A9c%20n%C4%83ng.pdf): language models, prompts, file knowledge and web search switch
- [VNPT SmartBot specifications](https://vnptai.io/smartbot/vi/engine-specs)
- [Contest rules](https://vnptai.io/sovereign-intelligence-now)
- `Sparry_Bao_cao_NCKH.pdf`: our baseline research report
