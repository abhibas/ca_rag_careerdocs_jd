# LEARNING

Concepts and interview answers, added after each explain-back (newest last). One entry per concept.

### Keys live in .env, not in code (step 0, 2026-12-17)
- **In plain words:** A key is a password that lets a program use a paid service. `.env` is a local file for such secrets. Code reads from it at run time, and git is told to ignore it.
- **Example from this project:** `setup_check.py` saves `LLM_API_KEY` and `PINECONE_API_KEY` in `.env`. `.gitignore` has `.env*`, and `git check-ignore -v .env` proves it.
- **Trade-off:** Safe from the repo, but each new machine needs its own `.env`, and a lost file means re-entering the keys.
- **How it can fail:** A key pasted into code or a log, a misspelled ignore rule, or `.env` committed before it was ignored (it stays in history). Check with `git check-ignore -v .env` and `git status --short` before each commit.
- **Interview question:** Where do you keep API keys, and how do you stop them reaching a public repo?
- **My answer (my own words):** "Keys are in the .env as they are private information, passwords, api's etc. By keeping in .env it is ignored from sharing to others, i.e. so it's not leaked. Putting it in code would make the key visible and open security risks."
- **A sharper version:** Add the cost: a leaked key lets anyone spend your money, and in a public repo it can be scraped within minutes. A key committed once stays in git history, so it must be revoked and replaced.
- **How it would be said in a team:** "Secrets live in the environment, not in source control."

### Test the check itself (step 1, 2026-12-17)
- **In plain words:** A check that has only ever passed proves nothing. You feed it a known bad input and confirm it fails the way you expect.
- **Example from this project:** `tools/leak_check.py` was run on a temporary repo with a planted file (dummy term, fake key, `.env`, bad file name, PDF with the term). It exited 1, named the rule and file, and printed no secret. A missing or empty terms file also fails.
- **Trade-off:** A little extra work now, for trust in the gate later. Tests only prove the cases you thought to plant.
- **How it can fail:** The check passes silently when it looks at nothing: an empty terms file, a wrong path, or an unreadable PDF. A planted test that only checks the pass case misses all of these.
- **Interview question:** How do you know a validation or gate check works?
- **My answer (my own words):** "So we know that it will fail and the response it gives. It is pumping water through the pipes to see if anything leaks in the logic."
- **A sharper version:** Add the silent-pass danger: a gate that has never been seen to fail may be failing to look. Test both sides: it fails on bad input, and it passes on clean input.
- **How it would be said in a team:** "We tested the test with a planted failure before trusting the gate."

### What a failing class check tells us (step G, 2026-12-17)
- **In plain words:** The class check for the first stage (reading documents: clean the text, cut it into chunks, read one table page through a model) has one test per piece we still have to build. A failing line before we build means "not built yet", not "something broke".
- **Example from this project:** On the real 28 documents the check passed 1 of 5 lines: the documents loaded (38 pages, 81 chunks). Four lines failed: the three unbuilt pieces, and the empty `pages_to_read_with_model` setting.
- **Trade-off:** A red check is a to-do list, but it only tells us a piece is missing, not that the plan is right.
- **How it can fail:** Reading red as "broken", or going green on the made-up test pages while the real documents still fail. Run the real-document line too.
- **Interview question:** A test suite is red at the start of a build. How do you tell expected failures from real ones?
- **My answer (my own words):** "It failed because we haven't built those pieces yet?"
- **A sharper version:** Name each red line and what builds it: cleaning (step 2), chunking (step 3), the model-read table page (step 4). Any red line outside that list is a real bug.
- **How it would be said in a team:** "Red is expected until each piece lands. Unexpected red stops the line."

### Cleaning pages before chunking (step 2, 2026-12-18)
- **In plain words:** Cleaning removes **text that repeats on every page and is not content** (headers, footers, page numbers, seal letters) before the text is cut into chunks. It runs once at ingestion, and the result is stored as chunks in the index, not re-done per question.
- **Example from this project:** On the made-up test report the cleaner removed the header, `Page N of 4` and 14 seal letters, and kept `Decision: approved` on both pages. On the 28 real documents it removed **nothing**, because they have none of those patterns. Their repeated body paragraphs were kept on purpose.
- **Trade-off:** Remove too little and **noise** sits in every chunk. Remove too much and **real content is lost**. We chose strict rules that we can explain, because losing content is the worse error.
- **How it can fail:** A **running title that changes**, a **short repeated heading** removed by mistake, **scanned pages** with no text, or a cleaner that does nothing and looks fine because the data was already clean. Check by **comparing before and after on real pages** and confirming each expected phrase is still there.
- **Interview question:** How do you clean documents before indexing them, and how do you know you didn't delete something that matters?
- **My answer (my own words):** "Repeated footer takes up search space, adds noise and crowds out the other critical information. The cleaner removed nothing as the specific cleaning steps built were not found. Repeated paragraphs could have more context relevant to an answer that a simple word match might identify as repetitious. Large chunks can change meaning of the doc itself and should be evaluated more carefully."
- **A sharper version:** A repeated footer is **identical text with no answer in it**, so it matches many questions equally and **does not help rank** any chunk. A repeated body paragraph is **real content** a question may cite, so cleaning keeps it. The cleaner removed nothing because the **three patterns it knows are absent** from these documents, and we proved nothing was lost by checking that **all 11 expected phrases** are still on their cited pages. Chunk size (your last point) is the **step 3** trade-off.
- **How it would be said in a team:** "Boilerplate stripping at ingestion, with a recall check on the golden phrases."

### Chunk size is a trade-off (step 3, 2026-12-18)
- **In plain words:** A chunk is the piece of a document that search finds and the model reads. **Chunk size** is how much text goes in one piece.
- **Example from this project:** The aim is 500 characters; real chunks came out 71 to 623 characters (median 427), cut only at sentence ends, bullets and table edges. One table of 12 rows stayed in a single chunk of 623 characters.
- **Trade-off:** **Small chunks** are precise but can separate a number from its label or a fact from its context. **Large chunks** keep context but **blur the topic** (the chunk matches many questions weakly), add **noise** and use more of the model's input and cost.
- **How it can fail:** A cut inside a sentence or table loses the fact. Chunks that are too large bury the answer; too small leave it without its meaning. Check by running the question set after each size change and comparing rows.
- **Interview question:** How did you choose your chunk size, and how would you test it?
- **My answer (my own words):** "Chunk size trades precision against context. A large chunk captures too much detail, i.e. noise. A small chunk can leave out critical detail."
- **A sharper version:** Say why: a **large chunk's meaning is an average of many topics**, so it matches a question less sharply, and it fills the model's input with text it does not need. A **small chunk can split a fact from its label**, so the model cannot tell what a number belongs to. Pick a size from **measured rows on your own questions**, not from a rule of thumb.
- **How it would be said in a team:** "We chunk on sentence boundaries and tune size against the eval set."

### When reading a page as a picture is worth the cost (step 4, 2026-12-18)
- **In plain words:** Plain extraction reads the text layer of a PDF and loses the layout. A **vision model** looks at the page as a picture and can write a table out as rows. It costs a model call, time and some risk of changed text.
- **Example from this project:** `pricing_test_report.pdf` pages 2 and 3: plain extraction wrapped 6 of 12 table rows over 3 to 4 lines and marked no table. The model gave one `|` row per line, all 12 rows with matching values. It also added one repeated sentence that is not on the page. Cost for 5 calls: about 0.0004 USD.
- **Trade-off:** **Fidelity of tables and layout** against **money, time (about 10 seconds a page) and output that can drift** from run to run.
- **How it can fail:** It can **add, drop or change text**, format a continued table differently, or add an empty header. Check by **comparing against plain extraction**, row by row and number by number.
- **Interview question:** When do you use a vision model for document ingestion, and how do you control its cost and errors?
- **My answer (my own words):** "Worth the cost when the simple approach can't accurately ingest it. It reads lines or data or breaks wrong, i.e. we lose fidelity. Sending as a picture allows us to use a vision model to capture the details of the document more accurately."
- **A sharper version:** Say when: only for **pages whose structure carries the meaning** (tables, forms, columns) and **that questions depend on**. Add the controls: **route by detection, not by hand**, **verify the output against the text layer**, **cache the result** so each page is paid for once, and **record the model and provider** per call.
- **How it would be said in a team:** "We route table-heavy pages to a vision model and verify them against the text layer."

### Keyword search: what it does well (step 5, 2026-12-18)
- **In plain words:** **Keyword search** scores a chunk by the question's words it contains. **BM25** counts rare words more, repeated words with diminishing returns, and discounts long chunks. It never understands meaning.
- **Example from this project:** Row 1 (BM25) found the expected page for 6 of 11 questions (recall 0.55, precision 0.16): all three table questions and A01, where the question's rare words ("pricing", "adopted", "plan") match. It missed A07, where the answer sits in a table row sharing only "pricing" and "tests" with the question. The starter's shared-words search also scored 6 of 11, with different winners.
- **Trade-off:** **Exact, rare, traceable matches** (names, codes, numbers) against **no grip on reworded questions**.
- **How it can fail:** The question and document use **different words** ("lower share who gave up" against "cut drop-off"), the question is made of **common words**, or the answer sits in a **table row** with little prose around it. A page-level score can also **overstate** success when a chunk on the right page does not hold the answer.
- **Interview question:** What can keyword search do that embedding search cannot, and what can it not do?
- **My answer (my own words):** "Keyword search can rank wording and prioritize, it can also do better with exactly matching numbers and is traceable?"
- **A sharper version:** Keyword search **matches exact strings**: names, codes like V-113, numbers and rare terms, which embeddings can blur. It is **traceable**: you can list which words matched and why a chunk ranked, it is **free and deterministic**, and it needs **no model**. What it cannot do is **match meaning** when the words differ. That is why we compare it with meaning search next, and why hybrid search merges the two.
- **How it would be said in a team:** "BM25 is the explainable baseline; embeddings cover paraphrase."

### Embedding and search by meaning (step 6, 2026-12-18)
- **In plain words:** An **embedding** is a list of numbers (here 4096) that stands for a text's meaning. The same model turns every chunk and every question into one. Search by meaning returns the chunks whose vectors point closest to the question's (**cosine similarity**).
- **Example from this project:** A03 ("how much lower was the share who gave up") found `experiment_results.pdf#1`, which says "drop-off 38% to 31%"; keyword search missed it. Row 2 recall 0.64 against 0.55 for keyword: a one-question gap, a tie.
- **Trade-off:** **Finds reworded questions** against **can pull topic neighbours and blur exact names and numbers**, and costs a model call per question.
- **How it can fail:** Question and chunks embedded by **different models** (the distances mean nothing); the answer row buried under same-topic chunks (A07); **run-to-run wobble** (7, 7, 6 of 11). Check by reading the retrieved column and the advisory phrase-in-chunk count.
- **Interview question:** What is an embedding, why must the question use the same model as the chunks, and when would you still use keyword search?
- **My answer (my own words):** "embedding is the process which raw source files are converted into a vector that can be queried based on the question to find the closest match using cosine similarity. by putting source files into an embedding we can extract meaning, as those chunks are retrieved and ingested along with the question to increase answer accuracry and relevance." On the same model: "you need the same model to essentially to have the same logic as the placement of the question and chunks may not be related. each model will map the vector differently and cause drift the user did not intend." On A03: "meaning search was able to infer that a drop and lower were similar and so retrieved the right chunk that had the information." On keyword: "keyword with high precision, and likely more true with numbers and something you need exact."
- **A sharper version:** An embedding is the **vector itself**: a point in one model's space where similar meanings sit close. **Chunks and question are both embedded with the same model**, because each model has its own space; mixed models give meaningless distances. Retrieval then ranks by cosine similarity; passing the chunks to the answer model is a **separate step** (generation). Use keyword search for **exact strings** (names, codes, numbers); precision is a score, not the reason.
- **How it would be said in a team:** "Meaning search ties keyword on recall here; we'd run both and merge."

### Hybrid search and rank fusion (step 7, 2026-12-18)
- **In plain words:** Hybrid search runs a keyword search and a search by meaning, then merges the two lists. **Reciprocal rank fusion (RRF)** gives each chunk `1 / (60 + rank)` in each list it appears in and adds the points; the top chunks by total are kept. The merge uses **positions only**, not scores.
- **Example from this project:** Row 3 (`row3-hybrid`) found 8 of 11 right pages against Row 2's 7 of 11 (wobble 7, 7, 6): a tie. It gained A02 (keyword brought in `one_on_one_notes.md#1`) and lost nothing. A07 and P01 stayed misses.
- **Trade-off:** **Covers what either search finds alone** against **ignoring how strong each match was**, plus one extra query per question. Gain here: one question, inside the noise.
- **How it can fail:** Both lists miss in the same way (A07, P01); a good chunk below rank 10 in both lists; the same chunk fetched by both takes one slot, so identical text in different chunks can still crowd the top 4. Check by reading the Row 3 table and the four-row comparison.
- **Interview question:** Why merge two search lists by rank and not by score?
- **My answer (my own words):** "the keyword and meaning search use different scales we can't compare them on score. but we can on rank as both are ranked, so we combine the two to get a single rank with a hybrid model that combines and provides a new ranking taking into consideration their existing rank"
- **A sharper version:** The two scores measure different things (word rarity against vector closeness), so adding them lets one search dominate. Ranks are comparable. It is not a model but a **formula** (`1/(60+rank)` per list, added). The cost: it throws away match strength, and a tie against meaning search is a valid result.
- **How it would be said in a team:** "We fuse the two result lists by rank (RRF); hybrid tied meaning search on our 11 questions."

## Entry template
### <Concept> (step N, date)
- **In plain words:**
- **Example from this project:**
- **Trade-off:**
- **How it can fail:**
- **Interview question:**
- **My answer (my own words):**
- **A sharper version:**
- **How it would be said in a team:**
