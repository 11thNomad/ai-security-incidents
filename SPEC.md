# AI's part in security incidents: spec

A study of AI's part in security incidents over time: charts of counts from public registers, pages on claimed AI-agent attacks, and a registry of fleet sightings.

This file is the source of truth for the project. Builder sessions read it before changing anything and add nothing it does not name. `CLAUDE.md` holds the rules for sessions and any amendments the owner has made to this spec.

Status: drafted on 2026-11-14 by an AI builder session (Claude). The owner approved it the same day with four changes, which an AI builder session wrote in from the orchestrator session's account of them: the public history starts clean, a correction made before publication never repeats the old wording, the lawyer's view comes before the right-of-reply notices, and the format says how each source was read. Open questions 5 and 8 were decided at that review and question 9 was answered; each is marked in place. Of the other open questions, 17, 18, 19, 20 and 27 were decided on 2026-11-23, 2, 3, 4, 16 and 22 were decided on 2026-11-25 with a part of question 6, and 1, 7 and 21 were decided on 2026-11-28, as this status says below. The rest are still open. The section headed "Proposed, not approved: contributions" is a proposal, and the rest of this file does not depend on it. The section headed "The timeline" was drafted on 2026-12-04 as a proposal, and the owner approved it the same day, as the decisions of 2026-12-04 below say. Until then this sentence said that it is a proposal too, and that the rest of this file does not depend on it either. That sentence is a correction of 2026-12-04, for the timeline.

Second revision, 2026-11-22. The owner changed the project's terms on 2026-11-22. The project is now a study of AI's part in security incidents over time, and the registry of fleet sightings is one part of it. An AI builder session (Claude) wrote this revision the same day from the orchestrator session's account of those terms. **The owner approved the second revision on 2026-11-22.** An AI builder session wrote the approval in from the orchestrator session's account of it. The approval settles no open question, chooses no register and publishes nothing. One correction was made after it, to the robots file that the fetch command reads. It is marked in place under "Fetching and counts".

Corrections after step E2, 2026-11-22. Step E2 built the validator's frame and found faults in this spec. An AI builder session (Claude) drafted corrections the same day: eight for those faults, and two additions. By the orchestrator session's account, the owner asked for the eight faults to be corrected and saw the two additions, and did not fix the wording of any. **The owner approved the corrections on 2026-11-23,** with the merge that brought them to the main branch. The owner approved on a summary of the corrections, and kept the rule that the drafting session proposed. An AI builder session wrote the approval in from the orchestrator session's account of it. Each is marked in place with the words "after step E2". They are: a named secret with one more word before its value; the fields that the run rule of the credential check skips, in the count files and the fetch log and in address fields, which were two faults; a link in a fixed page text; the value `none` for a register's `licence_url`, with a rule on what goes with it that is the drafting session's own proposal; the field name `owner` in the record file; a robots file that cannot be read; how a planted example names its check, and what the `planted` command covers; and two new open questions, 27 on a web address in a register's credit and 28 on coded fields in entries. The two questions settle nothing.

Decisions of 2026-11-23. The owner decided open questions 18, 19 and 20 on 2026-11-23, before step E3: the time bucket for counts, whether dated copies or only counts are kept, and where and when the fetch runs. The owner took this spec's recommendation for each as it stood, and did not fix the wording of any. An AI builder session (Claude) wrote the decisions in from the orchestrator session's account of them. Each is marked in place. The decisions choose no register and publish nothing. They did not choose the contact that the fetch command's user agent gives. The owner chose the user agent, with its contact, later on 2026-11-23, and step E5 wrote it into `data/record.toml`. Those two sentences were brought up to date on 2026-11-24, after step E6. Until then this paragraph said that the contact is not chosen.

Correction after step E3, 2026-11-23. Step E3 built the fetch command as this spec then stood. The command stopped whenever a host's robots file could not be read, and that included a host whose server answers that it has none. The owner decided on 2026-11-23 to change that one case. The fetch may go on when a host's server answers that it has no robots file. It still stops when the file is refused, broken or unreachable. The owner fixed no wording. An AI builder session (Claude) drafted the correction the same day from the orchestrator session's account of the owner's decision. The correction reaches the main branch only by a merge that the owner approves. Each change is marked in place with the words "after step E3". The changes are: step 3 of the fetch; the fetch log's fields, with one new field, `robots_absent`; the fetch log's example, with one new line and the count file that line names; and check CK-45. The correction settles no open question and names no register. It does not change how a robots file that was read is understood.

Decisions of 2026-11-23, for step E4. The owner decided open question 17 on 2026-11-23, before step E4, and chose six registers. Three are used for data, and three are named and linked only. The owner also decided open question 27, on a web address in a register's credit, and took this spec's recommendation as it stood. An AI builder session (Claude) wrote the decisions in from the orchestrator session's account of them. Each is marked in place. The decisions reach the main branch only by a merge that the owner approves. They publish nothing.

Correction after step E4, 2026-11-23. Before the first fetch, the owner decided on 2026-11-23 to start a correction in five parts. The owner's words were "Start with these", in answer to the question "Start the fix step with these five parts?". The owner saw the five parts in a table, each with the orchestrator session's recommendation, and fixed no wording. An AI builder session (Claude) drafted the correction the same day from the orchestrator session's account of the owner's decision. The correction reaches the main branch only by a merge that the owner approves. Each change to this file is marked in place with the words "after step E4". The changes are: a register's optional field `items_key`, and check CK-27 with it; a second reading of a robots file that was read, by RFC 9309's own rules; three clauses of check CK-45; three fields of the fetch log in which the run rule of the credential check is lifted; what a register's `terms_url` holds; and the sentence below on the steps that are done. The other changes of the correction are in `CLAUDE.md` and in one register's file. The correction settles no open question and names no register.

Correction after step E5, 2026-11-23. Step E5 fetched each of the three registers used for data once, on 2026-11-23. The same day the owner decided to remove the limit of one fetch of a register a day. The owner's words were first "we shouldnt have restrictions like one request a day, scan now". Asked "Keep the once-a-day limit on downloads?", the owner answered "Remove it". The owner fixed no wording. An AI builder session (Claude) drafted the correction the same day from the orchestrator session's account of the owner's decision. The correction reaches the main branch only by a merge that the owner approves. Each change to this file is marked in place with the words "after step E5". The changes are: publishing rule 12; the fetch command's row under "Parts"; step 3 under "How counts move"; the about page's section on registers; step 2 of the fetch, and the sentence after the steps; how a count file is named when one register is fetched twice on one day, and which count file is the latest; the reason given under open question 20; a sentence on a withdrawn check; check CK-27; and check CK-44, which is withdrawn. The other change of the correction is in `CLAUDE.md`. The correction settles no open question and names no register. It does not change where and when the fetch runs, which open question 20 decided. It does not change how the robots files and the terms are followed, or what happens to a register that asks to be left out.

Correction after step E6, 2026-11-24. Step E6 built the charts, the page where the registers disagree, and the `build` and `sitecheck` commands. Where this spec was unclear, it built a reading of its own, and its report listed each. Asked "Start the correction after step E6?", with the options "Start the correction" and "Go to E7 first", the owner answered "Start the correction" on 2026-11-24. The question set out four parts: this spec says the pages are written from Python without a template package; a register's file may give a note, so that the registers page can say that a register is not about AI; sentences that are no longer true are brought up to date; and the readings that step E6 built are written in as what is built. It said that the wording of the chart's note on the register that is not about AI, and a line under the comparison's charts on their scales, stay for step E7, and that the owner approves the correction at the merge. An AI builder session (Claude) drafted the correction the same day from the orchestrator session's account of the owner's decision. The correction reaches the main branch only by a merge that the owner approves. Each change to this file is marked in place with the words "after step E6". The changes are: the line on pages under "Stack", exit criterion 4, the build's row under "Parts", the first paragraph under "The site" and the repository layout, which no longer name a template package or `templates/`; a register's optional field `note`, the registers page's row under "The site", and check CK-27 with them; the status sentences on the steps that are done, the paragraph before the exit criteria, three rows of the table below, two sentences on the contact that the fetch command's user agent gives, and the row of step E6 in the build order; and, for the readings, exit criterion 3, what every page carries, the home page, the planted bad pages, four site checks, a chart's image, the lines of `pages/notices.toml`, and a build that lacks a fixed page text. The other changes of the correction are in one register's file, in `README.md`, and in the code and the tests. The correction settles no open question and names no register. It adds no check, no command and no rule, and changes the meaning of no rule.

Decisions of 2026-11-25, for step E7. The owner decided six open questions on 2026-11-25, before step E7: 2, 3, 4, 6, 16 and 22. Asked "Take my picks for the six questions that block step E7?", with the options "Take all six" and "Go one by one", the owner answered "Take all six". The question showed a table of the six questions, each with the orchestrator session's pick, why, and what it costs. The picks were the orchestrator session's, and some differ from this spec's recommendations. Each recommendation is left as it stood, and the decision is added below it. The decision on question 6 settles its part on trackers. Its part on catalogues of techniques stays open, and now blocks step E13. An AI builder session (Claude) wrote the decisions in from the orchestrator session's account of them. Each is marked in place. Four sentences were brought up to date with them: the status sentence on the open questions above, the opening of "Open questions", the sentence on the form of the chart under "The email", and the eighth of the other fixed constraints. The decisions reach the main branch only by a merge that the owner approves. They publish nothing.

Correction after step E7, 2026-11-26. Step E7 drafted the fixed page texts and built the `email` command. Where this spec was unclear, it built a reading of its own, and its report listed each. Asked "Start the correction after step E7?", with the options "Start the correction" and "Not yet", the owner answered "Start the correction" on 2026-11-26. The question gave five parts: step E7's readings are written into this spec; the spec says that the email also holds the register's note and the licence sentence; "the three kinds of entry" becomes "the kinds of entry"; the email gets the chart's note and the line that AI agents help compile the study; and, with the owner's yes, a builder session writes the owner's licence decision of 2026-11-25 into `CLAUDE.md`, under "Owner decisions". It said that the step runs locally, and that the owner approves it at the merge. An AI builder session (Claude) drafted the correction the same day from the orchestrator session's account of the owner's decision. The correction reaches the main branch only by a merge that the owner approves. Each change to this file is marked in place with the words "after step E7". The changes are: the status sentences on the steps that are done, one row of the table below and two new rows; the about page's rows `what-it-is` and `compiled-with`; a paragraph on two more readings of site checks; the rows of `pages/contribution-policy.toml` and `pages/email.toml` under "Fixed page texts", and a paragraph there on CK-16 and CK-21; a paragraph under "The data download" on the data page's licence words; the list of what the email holds, and a paragraph after it; check CK-27, a paragraph after the table of checks on which check owns a fault and on updates dated out of order, and two sentences on the planted examples; and the row of step E7 in the build order. The other changes of the correction are in `CLAUDE.md`, in `pages/email.toml`, in `README.md`, and in the code and the tests. The correction settles no open question and names no register. It adds no check, no command and no publishing rule, and changes the meaning of no rule.

Decisions of 2026-11-28, for step E8. Asked "Make putting the charts site online the next goal?", the owner answered "Aim for the charts site" on 2026-11-28. Then, asked "Take my picks for the six items before the charts site?", with the options "Take all six" and "Go one by one", the owner answered "all except lawyer question, we'll revisit before official GA". The question showed a table of the six items, each with the orchestrator session's pick, why, and what it costs. The picks were the orchestrator session's, and they are listed below. The same message said that the public repository's commits must use the owner's handle as author, not the owner's name, and that the export step sets this. The owner took five picks and did not take the second. So open questions 1, 7 and 21 are decided. Open question 13 is not decided, and the site opens without the email. Open question 23 is not decided. It no longer blocks building step E8, and the owner will revisit it "before official GA", in the owner's words. This spec does not say what those words mean. The recommendation of each of the five questions is left as it stood, and the decision, or the words that it is not decided, are added below it. The contact and the host are marked in place too. Step E8's row in the build order no longer waits on the email service. An AI builder session (Claude) wrote the decisions in from the orchestrator session's account of them. They reach the main branch only by a merge that the owner approves. Building step E8 publishes nothing. Creating the GitHub repository and publishing are the owner's acts.

The six picks, as the orchestrator session gave them, with a full stop in place of each semicolon:

1. Open with the charts alone (open question 21): yes. The entry pages follow later.
2. The lawyer (open question 23): ask one lawyer one question on the registers' licences. The owner did not take this pick.
3. The study's name (open question 1): "AI's part in security incidents", with a repository named `ai-security-incidents`.
4. The contact on the page on how to report or correct: a new email address made only for the study, which the owner creates.
5. The update email (open question 13): open without it. The updates page already says there is no sign-up yet.
6. The public repository and hosting: GitHub Pages on its free address, under the owner's handle. No domain for now. No analytics (this settles open question 7).

Decisions of 2026-11-29, for the quiet launch. Asked "Before the first push, lawyer first or a quiet launch?", with the options "Quiet launch" and "Lawyer first", the owner answered "Quiet launch" on 2026-11-29. The option, as offered, said: "You change your rule so that it reads: for the charts, the lawyer's view comes before the site is announced; for entries, before anything is published. Before you push, a builder adds one line beside each chart: "Counted by month by this study from the register's data". That covers the change notice in the plainest way. You push, the site goes up unannounced, and the lawyer question is answered before any announcement." The message that asked the question said that two registers are under CC BY 4.0, which asks for credit, a link to the licence and a note of any changes. It said that the open point is whether turning a register's list into monthly counts is a change that must be noted. The orchestrator session said that it is not a lawyer. So the owner's rule changed. For the chart parts, the lawyer's view comes before the site is announced. For entries, it comes before anything is published, as before. The option says "the charts", and this spec reads that as the chart parts. Open question 23 is still not decided. This spec does not say what "announced" means. Beside each chart and each table of counts on the pages, in each chart's image and in the email, the register's credit now stands with the line "Counted by month by this study from the register's data." On the pages and in the email, the sentence on the date of the data was reworded with it, so that the two sentences agree. Each change to this file is marked in place with the words "for the quiet launch". The changes are: a paragraph under "Before the chart parts are published"; open question 23, and the opening of "Open questions"; the credit that a chart's image carries; what the email holds; and the table of standing, which also records the merge of step E8. The other changes are in `CLAUDE.md`, under "Owner decisions", in `README.md`, and in the code and the tests. An AI builder session (Claude) wrote the decisions in from the orchestrator session's account of them. They reach the main branch only by a merge that the owner approves. They publish nothing. Pushing and publishing are the owner's acts.

Decisions of 2026-12-01, for the design step. The owner asked "this ui is very plain how cn we make it modern? did we use google web guidance?". The orchestrator session answered that that guidance was not used as a checklist. It listed six gaps: no meta description, a home title that repeats the name, no favicon, no social-preview tags, no dark mode, and small text inside chart images on phones. It sent a mockup of the style alone, and said that three things need changes to the build: the chart images, chart pictures in the cards, and a clearer home "every part" section. Asked "Start a design step for a modern look and Google's web guidance?", with the options "Start the design step" and "Not now", the owner answered "Start the design step" on 2026-12-01. The option, as offered, said that "a builder makes the modern look real and closes Google's gaps — the new style with dark mode; chart images that read well on phones; chart pictures in the cards; a description for every page, a fixed home title, a tab icon and preview-card tags; one PageSpeed Insights run on the live site, with its scores reported. The owner approves the look at the merge. Publishing it is one more push, on the owner's word." The six gaps are the orchestrator session's list. No page of that guidance was opened for this step. By the orchestrator session's account, it ran PageSpeed Insights on the live home page on 2026-12-01, and the run found that the separate style sheet held up the first drawing of the page. So the style now stands in the head of each page. The decisions change no rule and add no check. They change how the pages look, and not what they say, except for the new parts that the option names. Each change to this file is marked in place with the words "for the design step". The changes are: a paragraph under "The site" on the look, dark mode, the cards, the description, the preview tags and the tab icon; two lines of what every page carries; the four images of each chart, under "Charts and the page where the registers disagree"; how three site checks read the four images; open question 29, and the opening of "Open questions"; and the sentence on what is built, with the table of standing. The other changes are in `README.md`, and in the code and the tests. An AI builder session (Claude) wrote the decisions in from the orchestrator session's account of them. They reach the main branch only by a merge that the owner approves. They publish nothing. Pushing and publishing are the owner's acts.

Decisions of 2026-12-03, for the first update. Asked "Download November's data and update the live charts?", the owner answered "Update the data" on 2026-12-03. A builder session then fetched each of the three registers used for data once, the same day. Its final message asked three questions, each with its recommendation, and the owner answered "yes to all" the same day. The three questions, as that message gave them, each with its recommendation:

1. "Should the two tests and the README sentence be updated?" "I recommend a small step that rewrites them to say that lines 1 to 3 of the fetch log are step E5's, and that names this update's fetches. It should come before this branch merges, or with it."
2. "Should the home page be on the list of pages a data update changes?" "I recommend yes. It shows the chart that was fetched last, so it will change at every update."
3. "Should a reader re-read each register's terms before every update?" "I recommend that the owner decides this. Until then, the reading of 2026-11-23 stands."

The orchestrator session reads the yes to the third question as: each data register's licence and terms are read again in full before every update. This spec writes that reading in as one new rule, in three places. The owner fixed no wording. The fetches of 2026-12-03 came before the owner's answer. So for that update the readings came after the fetch and before the publication. The three register files record them, by the reader `ai-builder-u1a`. The yes to the first question changed two tests and one sentence of `README.md`, and nothing in this file. By the orchestrator session's account, the second question is about its own briefs, and it needs no change in the repository. Each change to this file is marked in place with the words "correction of 2026-12-03". The changes are: the rule "Licence and terms first" under "Registers"; step 1 under "How counts move"; and the row of step E18 in the build order. The table of standing has one new row for the decisions. The other changes are in `data/record.toml`, in three files under `data/registers/`, in `README.md` and in the tests. An AI builder session (Claude) wrote the decisions in from the orchestrator session's account of them. They reach the main branch only by a merge that the owner approves. They publish nothing. Pushing and publishing are the owner's acts.

Decisions of 2026-12-04, for the timeline. Asked "Approve the timeline design with the builder's recommendations?", with the buttons "Approve as recommended" and "Change some answers", the owner answered "Approve as recommended" on 2026-12-04, in the orchestrator session's conversation. The option, as offered, in the message that asked the question:

1. "A builder writes your answers into the spec and changes the rules those answers touch. You approve the wording when it is merged."
2. "In the same step, the builder rewrites our CompanyScope description. November's counts can then go live."
3. "Seven more steps build the timeline. Each step takes a few hours to a day of builder time, and each waits for your approval. No real event goes public before your sign-off."

The message showed five of the section's questions, TQ-1, TQ-2, TQ-3, TQ-5 and TQ-7, each with the recommendation of the AI builder session that drafted the section. It said: "The builder's report lists 6 smaller questions, all with recommendations", and it linked that report. So the approval covers all 11 recommendations of the report: the eight questions that the section numbers, and three that it did not. Those three were the report's questions 4, 7 and 8. This spec numbers them TQ-9, TQ-10 and TQ-11, here for the first time. The answers taken, each with its recommendation's words:

- TQ-1. "Is the timeline adopted as the study's main page, so that the study curates a list of its own?" Recommended: "yes, as a list that prints no count of its own."
- TQ-2. "Which kinds may go public before the lawyer's view?" Recommended: "guidance or policy alone, after the owner's sign-off and before the announcement. Every other kind waits for all three gates."
- TQ-3. "May the fields that "Timeline point 4" lists be kept and republished, which changes open question 19?" Recommended: "yes, from registers whose licence is open, with credit and a note of the change."
- TQ-4. "Which date orders the timeline?" Recommended: "the disclosure date, with the date it happened beside it where a source gives one."
- TQ-5. "What becomes of the second register?" Recommended: "as "Timeline point 5" says: its file rewritten in its new words, its counts kept with a note, and link only for the timeline."
- TQ-6. "Does the timeline list attacks directed by a person who uses AI as a tool?" Recommended: "yes, with the AI line, and the registry stays as it is."
- TQ-7. "Must the owner's own reading back each event that names the maker of the study's AI system?" Recommended: "yes."
- TQ-8. "Does the email carry events?" Recommended: "not until events are public."
- TQ-9, the report's question 4. "Should guidance on post-quantum migration that does not mention AI be on the timeline?" Recommended: inclusion rule 2 stands as drafted. Guidance on post-quantum migration that does not mention AI is shown only where a later event's source names it.
- TQ-10, the report's question 7. "May an event belong to more than one wave?" Recommended: yes. An event may belong to more than one wave, and `wave` becomes a list.
- TQ-11, the report's question 8. "Does the `maker_named` line pass down a chain?" Recommended: the line passes only to an event that names the maker's event directly, not further down a chain.

The words of TQ-1 to TQ-8 are the section's. The report gave its questions 4, 7 and 8 with real examples, which this spec does not name. So the words of TQ-9 to TQ-11 are the orchestrator session's account of those recommendations, without the examples. Each answer is written into the point of the section that it settles, and the section's list of questions is now the list of what was decided. The section is part of the approved spec. Until 2026-12-04 it was headed "Proposed, not approved: the timeline". The rules that "Timeline point 7" names were changed in their places. TQ-5 was carried out in the same step: an AI builder session read the second register's method page and its own page again on 2026-12-04, and rewrote that register's description in the study's own words. The decisions settle no other open question. TQ-6 does not decide open question 25, which asks whether an attack entry may cover an attack directed by a person. Nothing of the timeline is built yet: no event, no wave, no page of it and no check of it. Each change to this file is marked in place with the words "correction of 2026-12-04, for the timeline", or, inside the section, with the date and the question it settles. The changes are: the status paragraph's pointer to the section; the paragraph on the registers this file names; the sentence on what is built; "What the study publishes", with an eighth thing and a line on the chart parts; "What the study is and is not"; two lines of "Out of scope"; the home page's row under "The site"; the paragraph on the copy under "Fetching and counts"; publishing rule 9; a paragraph on events under "Before the chart parts are published"; open questions 5 and 19, and the opening of "Open questions"; and the section itself, its heading, its opening, the points its answers settle and its list of questions. The table of standing has one new row for the decisions. The other changes are in `CLAUDE.md`, under "Owner decisions", in `data/record.toml`, in one file under `data/registers/`, in one file under `data/comparisons/`, and in the tests. An AI builder session (Claude) wrote the decisions in, in step T2, from the orchestrator session's account of them. They reach the main branch only by a merge that the owner approves, and the owner approves their wording then. They publish nothing. Pushing and publishing are the owner's acts.

Decisions of 2026-12-05, after step T3. Asked "Approve T3 with the builder's 9 recommendations?", with the buttons "Approve as recommended" and "Merge only", the owner answered "Approve as recommended" on 2026-12-05. The option, as offered: "I merge and push T3 today. The live site does not change. A small next step writes the 9 answers into the spec." Then, asked "Start the spec step T3a now?", the owner answered "Start T3a" the same day. Both are as the orchestrator session gave them.

The 9 recommendations are those of step T3's report, under its heading "Questions for the owner". The report numbers its questions from 1 to 9, the most important first. The answers taken, each with the report's question and its recommendation in the report's words:

1. "How should TL-09 be built?" "No event field holds the `maker_named` line." Recommended: "step T6 builds TL-09 as a site check. It would refuse an event page without the line, for each event that `timeline.maker_events` names. This changes the kind in TL-09's row, so it needs your approval."
2. "Does the reading of "a date in the future" stand?" Recommended: "yes. The validator compares with the day the event was last checked, and reads no clock. A clock would make a build depend on the day it runs."
3. "How does a source show which register it is from?" "Step T3 matches the publisher word for word." Recommended: "in step T5, a source of role `register` names its register's key, as a count file does. Step T5 then builds TL-08's second part on the copied fields."
4. "Should the export stub draft events?" Recommended: "yes, before step T7 writes the first real events. Today a draft event would be exported whole."
5. "Should more wave IDs be reserved?" Recommended: "reserve `W-000` to `W-009`, as `EV-0000` to `EV-0009` are. Then the fixture can hold an event in two waves."
6. "Do the two hedged lines read well?" Recommended: "keep the two lines as reading 4 gives them."
7. "What fields does a `same_as` item have?" Recommended: "the four of a `responds_to` item, as step T3 built them."
8. "Should TL-05 refuse a `responds_to` quote of more than 15 words?" Recommended: "yes, as TL-02 does for an `ai` quote. That adds a clause to TL-05's row."
9. "What is a source's `revised`, and does an event's attribution keep `confirmed_by`?" Recommended: "step E9 names the date field of `revised`. An event drops `confirmed_by`, because an event has no responses."

Reading 4 of the report gives the two lines of answer 6: "The source says, with a hedge, that an AI system was affected." and "The source names, with a hedge, AI as a reason." Readings 5 and 6 of the report come with reading 4. A line carries the hedge only when each primary source that says it hedges. Two or three lines are joined with one space, in the rule's order. By the orchestrator session's account, answer 6 keeps readings 5 and 6 as well. The question and the option, as quoted above, do not name them. Each answer is written into the place it settles, and marked there with the words "after step T3, 2026-12-05". The changes are: under "The timeline", the rows of the fields `sources`, `same_as` and `attributions` and the paragraph on waves in "Timeline point 1", rule 1 of "Timeline point 2", the rows of the first, fifth, eighth and ninth checks in the table of the timeline's checks, and the paragraph on step T3 and the rows of steps T3, T5, T6 and T7 in "Timeline point 9"; and one paragraph under "The public tree". The table of standing has one new row for the decisions. The decisions settle no open question and change no other rule. They build nothing, and no check, page or file of the site changes with them. An AI builder session (Claude) wrote the decisions in, in step T3a, from the orchestrator session's account of them. They reach the main branch only by a merge that the owner approves, and the owner approves their wording then. They publish nothing. Pushing and publishing are the owner's acts.

| Part of this spec | Standing |
| --- | --- |
| The registry of fleet sightings and its adjacent records, the methods guide, the record format, the statuses, the readings, corrections and the change log, the public tree, publishing rules 1 to 8 with checks CK-01 to CK-38, the three gates before publication, and site checks S-01 to S-08 | Approved by the owner on 2026-11-14 |
| The study's purpose and scope, publishing rules 9 to 14, and every section that carries the line "New on 2026-11-22" under its heading | New on 2026-11-22. Approved by the owner the same day |
| What this revision changed inside approved sections, where the study needs it: the stack, the parts, the page list and the site checks, the repository layout, the ID series, two values in the record format, the first-source paragraph before publication, one sentence under "Approval gates", the checks from CK-39, the build order, and the steps the open questions block | New on 2026-11-22. Approved by the owner the same day |
| The corrections after step E2, wherever they are, each marked in place with the words "after step E2" | Drafted on 2026-11-22 by an AI builder session. Approved by the owner on 2026-11-23, with the merge that brought them to the main branch |
| The correction after step E3, wherever it is, each change marked in place with the words "after step E3" | Drafted on 2026-11-23 by an AI builder session. Approved by the owner on 2026-11-23, with the merge that brought it to the main branch. The owner's words, as the orchestrator session's record gives them, were "Merge it". The merge's message does not give them. This cell was brought up to date on 2026-11-24, after step E6 |
| The correction after step E4, wherever it is, each change marked in place with the words "after step E4" | Drafted on 2026-11-23 by an AI builder session. Approved by the owner on 2026-11-23, with the merge that brought it to the main branch. The owner's words, as the merge's message gives them, were "Merge all ten". This cell was brought up to date on 2026-11-24, after step E6 |
| The correction after step E5, wherever it is, each change marked in place with the words "after step E5" | Drafted on 2026-11-23 by an AI builder session. Approved by the owner on 2026-11-23, with the merge that brought it to the main branch. The owner's words, as the merge's message gives them, were "Merge all three". This cell was brought up to date on 2026-11-24, after step E6 |
| The correction after step E6, wherever it is, each change marked in place with the words "after step E6" | Drafted on 2026-11-24 by an AI builder session. Approved by the owner on 2026-11-25, with the merge that brought it to the main branch. The owner's words, as the merge's message gives them, were "Merge all eleven". This cell was brought up to date on 2026-11-26, after step E7 |
| The decisions of 2026-11-25, for step E7, wherever they are, each marked in place, and the four sentences brought up to date with them | Decided by the owner on 2026-11-25, and written in the same day by an AI builder session. Approved by the owner on 2026-11-26, with the merge of step E7 that brought them to the main branch. The owner's words, as the merge's message gives them, were "Merge, drop the link". This row was added on 2026-11-26, after step E7 |
| The correction after step E7, wherever it is, each change marked in place with the words "after step E7" | Drafted on 2026-11-26 by an AI builder session. Approved by the owner on 2026-11-28, with the merge that brought it to the main branch. The owner's words, as the merge's message gives them, were "merge all 8". This cell was brought up to date on 2026-11-28, for step E8 |
| The decisions of 2026-11-28, for step E8, wherever they are, each marked in place, and the sentences brought up to date with them | Decided by the owner on 2026-11-28, and written in the same day by an AI builder session. Approved by the owner on 2026-11-29, with the merge of step E8 that brought them to the main branch. The owner's words, as the merge's message gives them, were "Merge and approve". This cell was brought up to date on 2026-11-29, for the quiet launch |
| The decisions of 2026-11-29, for the quiet launch, wherever they are, each marked in place, and the sentences brought up to date with them | Decided by the owner on 2026-11-29, and written in the same day by an AI builder session. They reach the main branch only by a merge that the owner approves |
| The decisions of 2026-12-01, for the design step, wherever they are, each marked in place, and the sentences brought up to date with them | Decided by the owner on 2026-12-01, and written in the same day by an AI builder session. They reach the main branch only by a merge that the owner approves |
| The decisions of 2026-12-03, for the first update, wherever they are, each marked in place | Decided by the owner on 2026-12-03, and written in the same day by an AI builder session. They reach the main branch only by a merge that the owner approves |
| The decisions of 2026-12-04, for the timeline, wherever they are, each marked in place, and the section "The timeline" | Decided by the owner on 2026-12-04, and written in the same day by an AI builder session. They reach the main branch only by a merge that the owner approves |
| The decisions of 2026-12-05, after step T3, wherever they are, each marked in place | Decided by the owner on 2026-12-05, and written in the same day by an AI builder session. They reach the main branch only by a merge that the owner approves |

Eight steps of the build order are done: E1, E2, E3, E4, E5, E6, E7 and E8. What is built is this file, the rules in `CLAUDE.md` and the tests of their structure; the validator's frame, with the `validate` and `planted` commands and the checks marked for those steps; the `fetch` command; what step E4 wrote: the record file, `data/record.toml`, and one file under `data/registers/` for each of the six registers the owner chose; what step E5 wrote when it fetched the three registers used for data, once each, on 2026-11-23: the fetch log, `data/fetches.toml`, and one count file under `data/counts/` for each of those three registers; what step E6 built and wrote: the chart writer, the `build` and `sitecheck` commands with the site checks marked for that step, `validate --release`, one chart file under `data/charts/` for each register used for data, and one comparison file under `data/comparisons/`; what step E7 built and wrote: the `email` command, the checks marked for that step with the part of CK-11 that the page texts need, the six fixed page texts under `pages/`, and changes to the notes of one chart file and of the comparison file; what step E8 built and wrote: the `export` command, the record file's `site_url` with its value in `data/record.toml`, and the workflow `.github/workflows/pages.yml`; and what the step before the quiet launch built: the line "Counted by month by this study from the register's data." after the register's credit on the pages, in each chart's image and in the email, and the scan of the public tree, in the tests, that lets one email address stand in the section `contact` of `pages/contribution-policy.toml` and nowhere else; and what the design step of 2026-12-01 built: the look with its dark scheme, the four images of each chart, the chart's small image in each card of the page of charts, the grid of the home page's parts, each page's description and preview-card tags, the home page's title, and the tab icon; what the update of 2026-12-03 wrote: one more fetch of each register used for data, with its count file and its line in the fetch log, and the readings of the data registers' licences and terms of that day; and what step T2 wrote on 2026-12-04: the second register's `records`, series `definition` and `note`, rewritten in the study's own words from the readings of that day, and the comparison's note with them; and what step T3 built on 2026-12-05: the formats of the timeline's events and waves in the validator, five of the timeline's mechanical checks, and invented events and an invented wave in the tests' good fixture. Nothing else the spec describes is built yet. Of the timeline, no real event or wave exists, and no page of it is built. The first two of those sentences were brought up to date on 2026-11-23, after step E4. The second was brought up to date again on 2026-11-23, after the fetches of step E5. Both were brought up to date again on 2026-11-24, after step E6. Until then the first said that four steps were done, and the second did not name what step E6 built. Both were brought up to date again on 2026-11-26, after step E7. Until then the first said that six steps were done, and the second did not name what step E7 built. Both were brought up to date again on 2026-12-01, after step E8 and the step before the quiet launch. Until then the first said that seven steps were done, and the second did not name what those two steps built. The second was brought up to date again on 2026-12-01, for the design step. Until then it did not name what the design step built. The second was brought up to date again on 2026-12-04, as a correction of 2026-12-04, for the timeline. Until then it did not name what the update of 2026-12-03 and step T2 wrote, or say that nothing of the timeline is built. The second and the fourth were brought up to date again on 2026-12-05, after step T3. Until then the second did not name what step T3 built, and the fourth said that nothing of the timeline is built: no event, no wave, no page of it and no check of it. The title of this file and the line under it are the project's name and one-line purpose as the project template holds them. The purpose line was changed on 2026-11-22 to describe the study, through the template's answers and not by hand. An AI builder session chose its wording, and the owner approved it with the second revision. The name was changed on 2026-11-28, for step E8, when the owner decided open question 1. An AI builder session changed the template's `project_name` answer and the titles of this file, `CLAUDE.md` and `README.md` by hand, and did not run the template. Until then this sentence said that the name is still the working name, chosen when the registry was the whole project, and that it changes with open question 1 in the same way as the purpose line.

Words. In the sections approved on 2026-11-14 this file says "the record" for the whole project, because the registry was then the whole project. Read "the record" there as "the study". The **registry** is the part that holds fleet records and adjacent records. The file `data/record.toml` keeps its name.

Three things hold for this file itself. It names no real company, group or person as taking part in any sighting or attack. It names real registers in one place only: the decision of open question 17, which names the six registers the owner chose on 2026-11-23. Until that decision this sentence said that the file names no real register. Two quotations name the second of those registers by the name of its site as well: the option the owner was offered for the design step, in the section "The timeline", and the option the owner was offered on 2026-12-04, in the decisions of that date. Each is the option as offered. That sentence is a correction of 2026-12-04, for the timeline. Every worked example in it is invented, is labelled as invented, and is set in 2031 so that nothing in it can be taken for a real event. Where it states a fact about something outside this project, it gives the page's address and the date an AI builder session opened that page. That session read the passages it relies on, not each page in full.

## Purpose and scope

### What the study publishes

*New on 2026-11-22. Approved by the owner the same day.*

The project is a study of AI's part in security incidents over time. It is aimed at two kinds of reader: people who defend systems, and students of security.

It publishes eight things:

1. **Charts.** Two-dimensional charts of counts over time. The counts come from public registers under open licences. Each register is named, linked and credited as its licence asks.
2. **Attack entries.** One page for each claimed AI-agent attack the study examines: what the source claims, what its evidence shows, what was affected and the published fix, with a status.
3. **The registry of fleet sightings.** Fleet records with stable IDs and a status on each claim, and the adjacent records beside them.
4. **The page where the registers disagree.** Counts of the same kind of thing from different registers, side by side.
5. **The methods guide,** labelled as untested.
6. **A corrections page, a change log and the data as a download.**
7. **An email every two weeks** with one chart.
8. **The timeline.** A dated list of events, each with what its sources say about AI's part, in their words. The study curates it, and it prints no count of its own. Its section is "The timeline". The eighth thing, and the word "eight" before the list, are a correction of 2026-12-04, for the timeline. Until then the list had seven things. Step T3 built the formats of its events and waves, and five of its checks, with invented events only. No page of it is built yet. Those two sentences were written on 2026-12-05, after step T3. Until then this paragraph said that nothing of the timeline is built yet.

Three words are used the same way everywhere below:

- A **register** is a public list that someone else keeps and publishes, from which the study takes counts.
- A **count** is the number of items one register lists in one period. It is always that register's count. Counts from different registers are never added, averaged or merged.
- The **chart parts** are the registers, the counts, the charts and the page where the registers disagree. They name no operator. The events on the timeline are not chart parts. That sentence is a correction of 2026-12-04, for the timeline.

### The registry of fleet sightings

A **sighting** is a publicly reported case of AI agents acting on the open internet in a way their operator had not announced. The **operator** is whoever runs the agents. A **service operator** is someone else: whoever runs a site or service the agents touched.

The unit is the **fleet**: a group of agents that the published reports treat as one body of activity. A fleet is followed over time under one ID that never changes. Every claim made about it carries its own status.

The registry holds two kinds of entry:

- **Fleet records.** One per fleet.
- **Adjacent records.** Cases that sit next to fleets and are not fleets: a single agent, or an evaluation in which access to the internet was intended. Each one says why it is not a fleet record.

The study has two more kinds of entry. A **method** says what the agents in these records were seen to do, written for the people who run affected services; together the methods make up the methods guide. An **attack entry** covers one claimed AI-agent attack, and is new on 2026-11-22.

### What the study is and is not

The study is:

- **A compilation.** It is built from what others have published and what public logs show. For each claim it says who makes the claim, what their evidence shows, and what the parties named have said in response.
- **Dated.** Every entry carries the date it was last checked against its sources, and every chart carries the date of its data.
- **Correctable.** Every correction is logged in public with its date.

The study is not:

- **Real-time.** It is updated in batches. An entry says what was known on the date it was last checked.
- **Security advice.** The methods guide describes what others report having seen. No sign in it has been tested against real traffic.
- **An attribution.** The study makes no attribution of its own. It reports the attributions others have made, each with its basis and with its hedge kept. It does not call anything an attack, a breach or a crime in its own voice; such words appear only as a source's words, attributed to that source.
- **Complete.** It holds the cases its compilers found and could source, and the counts of the registers it uses.
- **A product.** It sells nothing and writes no private reports.
- **A register of its own.** Every count it shows is some register's count, stated as that register's. It keeps no tally of its own. Since 2026-12-04 it curates one list of its own, the timeline that the section "The timeline" describes. The timeline prints no count of its own either. Those two sentences are a correction of 2026-12-04, for the timeline.
- **Three-dimensional.** Its charts are flat. A 3D view is not part of the study.

### Who it is for

The study is aimed at people who defend systems and at students of security. Among them:

- People who run small public services (wikis, link shorteners, registries, data portals, scanning services) and want to know what this kind of activity looks like from their side.
- Researchers and reporters who need a stable ID and a dated status for a case they are writing about.

It also serves the parties named in an entry, who can see exactly what is said about them, on what basis, and how to correct it.

### Out of scope

- Attacks directed by a person who uses AI agents as tools. That is a different subject from agents acting unannounced. The record does not list such cases, and the about page says in one sentence that they are out of scope. Since 2026-12-04 the timeline lists such an attack where a source says AI was used, with the line on AI's part that "Timeline point 2" gives. The registry still does not list such cases. The about page's sentence stands as it is until the timeline is public. Those sentences are a correction of 2026-12-04, for the timeline.
- Investigation of the record's own: no lures, decoys or honeypots, no scanning, no contact with any agent or its operator's systems.
- Detection rules ready for use.
- Alerts, feeds of live activity, or anything that claims to be current to the day.
- Selling anything, and private reports for anyone.
- A 3D view of anything. This is new on 2026-11-22, as are the two lines after it.
- Counts of the study's own, and any total made by adding registers together. The timeline is not such a count: it prints no count of its own. That sentence is a correction of 2026-12-04, for the timeline.
- Copying a register that has no open licence, and using a register that has asked to be left out.

## What done looks like

These are the exit criteria for the whole build. Each is decided by the exit code of one named command, never by a person's or a model's reading. The commands of the first seven criteria exist today: `python -m pytest`, `python -m fleetrecord validate`, `python -m fleetrecord planted`, `python -m fleetrecord build` with its `--check`, `python -m fleetrecord sitecheck` and `python -m fleetrecord validate --release`. All but the first cover the checks and the pages built so far. Step E8 built the `export` command of the last criterion on 2026-11-28. Those three sentences were brought up to date on 2026-11-24, after step E6. Until then they said that the commands of the first three criteria exist, and that `validate` has no `--release` yet. The sentence on the `export` command was brought up to date on 2026-11-28, for step E8. Until then it said that the command does not exist yet. The build order says which step builds each of the others, under these names. Renaming one is a change to this spec.

`fleetrecord` is the name this spec gives to the repository's Python package and command line. Each command works on the repository it is run in unless `--root` names another folder.

1. **The test suite passes.** `python -m pytest` exits 0. The suite blocks the network, so it also fails if anything but the fetch command tries to use it.
2. **The record's own files pass every mechanical check.** `python -m fleetrecord validate` exits 0 only if every file under `data/` and `pages/` passes every check marked mechanical under "The publishing rules as checks". `python -m fleetrecord validate data` and `python -m fleetrecord validate pages` check one folder alone. The steps before E7 need the first, because the page texts are drafted in step E7.
3. **Every planted bad example is refused.** `python -m fleetrecord planted` runs the validator on each folder under `tests/planted/` and exits 0 only if every mechanical check has at least one planted example, each example is refused, and each is refused by the check it was planted for and by no other. The same can be seen one example at a time: `python -m fleetrecord validate --root tests/planted/<example>` exits non-zero. An example for a check that holds only for a release, such as CK-52, is validated with `--release`, by `planted` and one at a time alike. That sentence was added on 2026-11-24, after step E6. Until the last mechanical check is built, `planted` covers the checks built so far: it exits 0 only if each of those has an example, and it says nothing of a check that is not yet built. That sentence was added on 2026-11-22, after step E2.
4. **The build produces every listed page from the data alone.** `python -m fleetrecord build --out <folder>` exits 0 only if it wrote every page in the page list under "The site", reading nothing but `data/` and `pages/` and opening no network connection. Until 2026-11-24, after step E6, this criterion named `templates/` as well.
5. **The built site carries what it must and loads nothing from elsewhere.** `python -m fleetrecord sitecheck <folder>` exits 0 only if every site check under "The site" passes.
6. **The build can be repeated.** `python -m fleetrecord build --out <folder> --check` exits 0 only if building twice from the same files gives the same bytes.
7. **A release has what a comparison needs.** `python -m fleetrecord validate --release` exits 0 only if every check passes and, beside them, the two that hold only for a release: at least two registers are in use, and there is at least one comparison. A release build runs it first. This criterion is new on 2026-11-22.
8. **The public tree holds nothing unreviewed.** `python -m fleetrecord export --out <folder>` exits 0 only if the tree it wrote passes `python -m fleetrecord validate --root <folder>` and holds no text of a `draft` entry or guide section.

## Architecture

### Stack

- **Python 3.11 or later.** The data files are TOML, and Python's standard library reads TOML through `tomllib`. The [`tomllib` documentation](https://docs.python.org/3/library/tomllib.html), opened on 2026-11-14, says the module was added in version 3.11 with support for TOML 1.0.0, and that it does not support writing TOML. So the data files use TOML 1.0.0 only, and the one command that writes TOML (the change-log command) writes its few fixed lines with plain string formatting.
- **Pages.** The pages are HTML that the build writes from Python, with the standard library and no template package. Every element of a page is written by the build's own code. Every text from a file is escaped on its way into a page: the code passes it through the standard library's `html.escape`, with its `quote` argument set, and lets through as markup only what the build's own code wrote. The one markup a fixed page text may hold is a link written `[words](address)`. The build writes that link itself, and escapes the rest of the paragraph. A test builds the pages from a text that holds markup, and finds it escaped on every page and in every image. This line was rewritten on 2026-11-24, after step E6, to say what step E6 built. Until then it said that the pages are HTML rendered with Jinja, with Jinja's `autoescape` setting turned on for every template. Jinja was never installed, and no step wrote a template.
- **Charts.** Still images that the build composes itself, as SVG files, with plain string formatting and no package. The [SVG 2 specification](https://www.w3.org/TR/SVG2/intro.html), opened on 2026-11-22, describes SVG as a language for two-dimensional graphics that uses XML syntax. No chart needs a script, so no page gets one. This line is new on 2026-11-22.
- **Tests.** pytest. The suite is offline and makes no model calls.
- **No Node toolchain,** no JavaScript build step and no JavaScript on the pages.
- **Pinned dependencies.** `requirements.txt` pins every installed package.

The validator uses three more standard-library modules, each documented on a page opened on 2026-11-14: [`hashlib`](https://docs.python.org/3/library/hashlib.html) for SHA-256, [`json`](https://docs.python.org/3/library/json.html) for the canonical form that is hashed and for the data download, and [`ipaddress`](https://docs.python.org/3/library/ipaddress.html) to decide whether a string is an IP address.

### Parts

| Part | What it is responsible for | Kind |
| --- | --- | --- |
| Entries, `data/fleets/`, `data/adjacent/`, `data/attacks/`, `data/methods/` | One file per fleet record, adjacent record, attack entry and method | Files. AI sessions draft them from published sources; the owner reviews every one |
| Guide sections, `data/guide/` | The signs and the responses of service operators, grouped by kind of service | Files, drafted and reviewed the same way |
| Record file, `data/record.toml` | The record's name, the list of readers, and which AI system helped compile it | File |
| Register files, `data/registers/` | One file per source register: its licence, the credit its licence asks for, and whether it is used for data, linked only, or left out | Files. An AI session or the owner drafts them; the owner approves each one |
| Count files and the fetch log, `data/counts/` and `data/fetches.toml` | One register's counts on one day, and the record of each fetch | Files, written by the fetch command and never by hand |
| Change log, `data/changelog.toml` | Every change to an entry since its text was first fixed | File. Lines are written by the change-log command |
| Fixed page texts, `pages/` | The about page, the corrections policy, the contribution policy, and the lines every page carries | Files. The words are the owner's |
| Validator | Refuses any file that fails a mechanical check | Plain code |
| Change-log command | Adds a line to the change log with the entry's content hash and statuses | Plain code |
| Sign-off command | Records the owner's sign-off date and the hash of what was signed | Plain code, run by the owner only |
| Build | Turns `data/` and `pages/` into static pages and the data download. Until 2026-11-24, after step E6, this row named `templates/` as well | Plain code |
| Site check | Checks the built pages | Plain code |
| Pack command | Lays out everything the owner needs before publication, in a folder outside the repository | Plain code |
| Export command | Writes the public tree from the working repository: everything but the text of `draft` entries | Plain code |
| Fetch command | Reads one register and writes dated counts. The words "at most once a day" were taken out on 2026-11-23, after step E5 | Plain code. **The only part that touches the network** |
| Chart and comparison files, `data/charts/` and `data/comparisons/` | What to draw, and which series to set side by side | Files. The owner approves each one |
| Chart writer | Draws each chart as a still image from the latest count file. It is part of the build | Plain code |
| Email command | Writes one email with one chart. It sends nothing | Plain code |
| Compiling and re-checking | Reading sources, drafting entries, re-checking them | **AI sessions, which call a model,** and the owner |
| Publication | Notices to parties, the lawyer's view, sign-off, making anything public | The owner |

No model takes part in a check, a hash, a status computation, the build or the site check. AI sessions draft text for the owner's review, and the pages say so.

### How data moves

1. A source is published somewhere. A reader, who is a person or an AI agent, reads it in full, reads extracts of it, reads a summarising tool's account of it, or does not open it. The entry says which.
2. An AI session or the owner drafts or changes an entry file under `data/`. The entry starts in the state `draft`, and a `draft` may rest on any kind of reading or on none.
3. The validator checks every file.
4. Readers read, in the page's own words, whatever the entry needs read before it can be published.
5. The owner reads the entry against its sources and signs it off. The sign-off command records the date and the content hash.
6. The change-log command adds the entry's first line, of kind `entered`. From here on, every change to the entry's content needs a new sign-off and a new line.
7. The owner gets a lawyer's view that covers the entry and records its date. Whether and how to send the notices is one of the questions put to the lawyer.
8. After the lawyer's view, the owner sends a right-of-reply notice to each party the entry names and records the date. The wait runs.
9. The lawyer's view and the replies lead to changes, each one signed and logged. Until the entry is published, a logged change says what kind of thing changed and never repeats the old wording.
10. When everything under "Before publication" is met, the owner sets the entry's state to `publishable`.
11. The build writes the pages and the data download. The site check passes.
12. The export command writes the public tree, and the owner publishes it.

### How counts move

*New on 2026-11-22. Approved by the owner the same day.*

1. The owner chooses a register. A reader reads its licence and its terms in full, and the register's file records what they say and the credit the licence asks for. Before each update, a reader reads them again in full, and the register's file records those readings too. That sentence is a correction of 2026-12-03, for the first update.
2. The owner approves the register's file. A register is used for data only after that.
3. The fetch command reads the register. It counts by the series in the register's file, and writes a dated count file and a line in the fetch log. The words "at most once a day" were taken out of this step on 2026-11-23, after step E5.
4. The validator checks the register's file, the count file and the fetch log.
5. The owner approves the new files, like every change under `data/`.
6. The owner approves a chart file, which says what to draw, or a comparison file, which says which series to set side by side.
7. The build draws each chart as a still image from the latest count file. It writes the chart's page with the register's credit and link, the date of the data and a table of the same numbers. From the same counts it builds the page where the registers disagree.
8. The email command writes one email with one chart. The owner sends it.

### The site

The site is static. It is built from the files in `data/` and `pages/` and from nothing else: no database, no network call, no clock. The build writes each page from Python, as "Stack" says. It reads without JavaScript, because it has none. Until 2026-11-24, after step E6, this paragraph named `templates/` as well, and did not say how the pages are written.

Hosting. The owner decided on 2026-11-28 that the site is hosted on GitHub Pages, on its free address under the owner's handle, with no domain for now. The public repository is the one open question 1 names. So the site's address is the repository's GitHub Pages address, `11thnomad.github.io/ai-security-incidents/` over HTTPS, and the record file gives it in full as `site_url`. Its site has no analytics, which settles open question 7. As step E8 built it, the public tree carries one GitHub Actions workflow, `.github/workflows/pages.yml`. On each push to the public repository's `main` branch, it runs `validate --release`, a release build and the site check, and deploys the built folder to GitHub Pages. It installs no package and runs no fetch. Creating the public repository, turning on GitHub Pages and pushing are the owner's acts. `README.md` gives the owner's steps. This paragraph was added on 2026-11-28, for step E8.

The pages:

| Page | Address | What it holds |
| --- | --- | --- |
| Home | `/` | What the study is, in two or three sentences, the latest chart with its credit, and links to every part. New on 2026-11-22. From step T6 the home page becomes the front of the timeline, as "Timeline point 6" says. Until then it holds what this row says. Those two sentences are a correction of 2026-12-04, for the timeline |
| Charts | `/charts/` | Every chart: its title, its register and the date of its data. New on 2026-11-22 |
| Chart | `/charts/<key>/` | One chart as a still image, with its register's name, credit and link, the date of the data, the register's own definition of each series, and a table of the same numbers. New on 2026-11-22 |
| Where the registers disagree | `/compare/` | Each comparison: the series side by side, each under its register's name, credit and data date, with each period in which the counts differ marked in words. New on 2026-11-22 |
| Registers | `/registers/` | Every source register: its name, publisher, link, licence and credit, and whether it is used for data, linked only, or left out at its own request. New on 2026-11-22. Since 2026-11-24, after step E6, it also shows a register's note beside its name, where the register's file gives one |
| Registry index | `/fleets/` | Every published fleet record: ID, name, dates observed, venue, headline status with its note, date last checked. Counts by status, computed from the entries. Its address was `/` until 2026-11-22 |
| Fleet record | `/fleets/<id>/` | One page per fleet record that has ever been published, including one that is now suspended or withdrawn |
| Adjacent records | `/adjacent/` | Every published adjacent record, with the reason each is not a fleet record |
| Adjacent record | `/adjacent/<id>/` | One page per adjacent record |
| Claimed attacks | `/attacks/` | Every published attack entry: ID, name, what was affected, headline status with its note, date last checked. New on 2026-11-22 |
| Claimed attack | `/attacks/<id>/` | One page per attack entry. New on 2026-11-22 |
| Methods guide | `/methods/` | The guide's cautions, the index of methods, and the sections by kind of service |
| Method | `/methods/<id>/` | One page per method: the method, the records it was seen in, the evidence line, and the sections that cover it |
| Guide section | `/methods/for/<key>/` | One page per kind of service: the signs, each marked reported or inferred, and what other service operators did |
| Corrections | `/corrections/` | The corrections policy, then every correction, suspension, restoration and withdrawal, newest first |
| Change log | `/changes/` | Every line of the change log, newest first |
| Data download | `/data/` | What the download holds and its licence, with a link to `/data/record.json` |
| About | `/about/` | See "What the about page must say" below |
| How to report or correct | `/report/` | The contribution policy: what the record accepts and the route for sending it |
| Updates | `/updates/` | The date of the last update, and the place for the email sign-up. Until the owner opens a sign-up, the page says there is none yet |

Two parts of the home page come from other files, as step E6 built them. Its two or three sentences are the paragraphs of the about page's section `the-study`. Its latest chart is the chart whose data was fetched last, by the time the fetch log gives for the chart's count file. Among charts fetched at the same time, it is the first by key. This paragraph was added on 2026-11-24, after step E6.

The look, for the design step. Since 2026-12-01 the pages have a modern look, with light and dark colours. A page takes the dark ones when the reader's system asks for a dark scheme. The style stands in a `style` element in the head of each page, and there is no style sheet file. It loads nothing: no font, no image and no other style sheet. It holds no rule that hides text, no comment and nothing that moves. Each colour of its text has a contrast of at least 4.5 to 1 with its background, in both schemes. A page reads without its style, as plain HTML in its order. The page of charts shows each chart's small image in its card, linked to the chart's page, with the register's credit beside it, as every chart has. The home page shows its parts as a grid of cards, with the same words. The home page's title gives the study's name once. Every other page's title is its own title, then the name. Each page's head gives a description in words the page already shows. On the home page it is the paragraphs of the about page's section `the-study`. On the page of charts it is the page's heading and each chart's title. On a chart's page it is the chart's title, then the register's note where its file gives one, then the first words of its credit, which name the register and its publisher. The note stands before the credit, so that a search result that cuts the description short still says it, such as that a register is not about AI. The note was added to the description on 2026-12-02. Asked whether to add one register's note, that it is not about AI, to the description of its chart's page, the owner answered "Yes, add it". On the page where the registers disagree it is the page's heading and each comparison's title. On the registers page it is the page's heading and each register's name. On the data page it is the page's first paragraph. On a page of a fixed page text it is the text's title, then the first paragraph of its first section, with a link given as its words. The head also gives the preview-card tags `og:title`, `og:description` and `og:type`, and `twitter:card`, `twitter:title` and `twitter:description`, with the page's title and description. Where the record file gives `site_url`, it gives `og:url`: the page's full address under it, as the email gives it. No card has an image. The standard library draws no text into a PNG, and a picture of counts without its credit would break S-09. Every page links a small tab icon, `icon.svg`, a still image of the site. The tests hold each of these parts. No site check does: open question 29 asks whether one should. This paragraph was added on 2026-12-01, for the design step.

What every page carries:

- The record's name and the same links to the pages above.
- The standing lines from `pages/notices.toml`: that the record is not real-time, that it is not security advice, that it reports what sources say and makes no attribution of its own, and that AI agents help compile it and the owner reviews every entry. Each links to the about page.
- The date of the latest line in the change log, as the date the record last changed. While the change log has no line, the page says "Last changed: no line in the change log yet." in its place. That sentence was added on 2026-11-24, after step E6.
- A link to the page on how to report or correct.
- In its head, a description and the tags a site reads to show the page in a preview card, as the paragraph on the look below says. New on 2026-12-01, for the design step.
- A link to the site's tab icon, `icon.svg`. New on 2026-12-01, for the design step.

What every entry page carries as well:

- The ID, the headline status, the status of each claim, and the date the entry was last checked and by which kind of reader.
- Each claim as two separate lines: what the source claims, and what its evidence shows.
- Every source with its publisher, date and address, and each reading of it: who read it, a person or an AI agent, on what date, and in which of the ways listed under "The record format", in the words that table gives. A source nobody opened says so, and says when it is known from search summaries only.
- Beside each claim, attribution, figure, response and quote, the weakest reading it rests on.
- Every figure with its source. Figures that measure the same thing are shown side by side with the words "sources differ". The build never adds, averages or chooses between them.
- For each party named, whether a right-of-reply notice was sent and whether a reply came.
- The corrections made to this entry, with their dates.
- Where the entry names the company that makes the AI system the record is compiled with, the `maker_named` line from `pages/notices.toml`, which says so and links to the about page.
- On an attack entry's page, since 2026-11-22: what was affected, and the published fix with a link to the vendor's or the maintainer's own advisory, or the words that no fix was found by the date the entry was last checked.

Every page of the methods guide, the index, each method and each section, also carries the untested label from `pages/notices.toml`.

The site shows no ranking, count or league table by operator. A count of records per named operator would be an attribution of the record's own, assembled from other people's hedged ones (open question 14).

The record's pages and its email update carry no offer, price, advertisement or sales element of any kind. The record sells nothing. No check can decide this one: it rests on the owner's read of the fixed page texts and of each update before it goes out.

What the about page must say. Each item is a section of `pages/about.toml` with a fixed `id`, so a missing one can be refused:

| Section `id` | What it says |
| --- | --- |
| `the-study` | What the study is, what it publishes and who it is for. New on 2026-11-22 |
| `what-it-is` | What a sighting is, what a fleet is, and what the kinds of entry are. Until 2026-11-26, after step E7, this row said "the three kinds of entry". Since 2026-11-22 the kinds of entry are fleet records, adjacent records, methods and attack entries |
| `not-real-time` | That the record is updated in batches and every entry shows the date it was last checked |
| `not-security-advice` | That nothing in the record is security advice and no sign in the methods guide has been tested |
| `no-attribution` | That the record makes no attribution of its own, and names an operator only on the operator's confirmation or in the finders' own hedged words |
| `out-of-scope` | In one sentence, that attacks directed by a person who uses AI agents are out of scope |
| `ai-help` | That AI agents help compile the record: they read sources, draft entries and re-check them |
| `how-sources-are-read` | How sources are read: that AI agents do the reading; that a reading is of the whole text, of extracts around chosen search terms, or of a summarising tool's account, and that some sources are not opened at all; and that every entry shows which kind each source had |
| `registers` | That every count is one register's count, credited under that register's own licence and never added to another's; and that a register that asks to be left out is left out. New on 2026-11-22. The words on fetching each register at most once a day were taken out on 2026-11-23, after step E5 |
| `owner-reviews` | That the owner reviews every entry before it is published and signs it off |
| `compiled-with` | Which AI system the record is compiled with and which company makes it; that this company appears in the record; and that its entries are treated like any other. As step E7 drafted the page texts, this section names the AI system and its maker, as CK-21 asks, and no other fixed page text names either. The `maker_named` line names neither. A test holds that. Those three sentences were added on 2026-11-26, after step E7. Since 2026-12-01, and until entries are published, the section says instead that this company may appear in the study's entries, that no entry is published yet, and that an entry that names it is treated like any other |
| `statuses` | The four statuses and how a headline status follows from the claims |
| `corrections` | How to ask for a correction and where corrections are logged |
| `owner` | Who the owner is, in the words the owner chooses |
| `nothing-sold` | That the record sells nothing |

The pages load no third-party script, tracker or analytics, and set no cookie, unless the owner decides otherwise (open question 7). The site checks below are mechanical. Each one gets a planted bad page in the step that builds the check, which the last column names. The planted bad pages are under `tests/planted-pages/`, one folder for each. Each is the preview build of the good fixture with one thing broken. The tests run each one. From step E13, the `planted` command runs them too. Those four sentences were added on 2026-11-24, after step E6.

| Check | Name | What it refuses | Built in |
| --- | --- | --- | --- |
| S-01 | every-page-present | A page in the list above that the build did not write; a published entry with no page | E6, widened in E13 |
| S-02 | standing-lines | A page without the standing lines, the date the record last changed, or the link to the report page | E6 |
| S-03 | untested-label | A page of the methods guide without the untested label | E13 |
| S-04 | nothing-from-elsewhere | A `script` element, an inline event handler, or any image, style sheet, font, frame or form that loads from or posts to another host without the owner's recorded decision | E6 |
| S-05 | unpublished-stays-out | Text from a `draft` entry, or the content of a suspended or withdrawn entry, on any page of a release build or in the data download | E13 |
| S-06 | entry-page-complete | An entry page without its ID, its statuses, its last-checked date, the opened-or-not state of each source with the kind of each reading, or the weakest reading beside each item that has one | E13 |
| S-07 | no-hidden-text | Text hidden from a human reader: an element with the `hidden` attribute or a style that hides it, or a comment that holds prose | E6 |
| S-08 | preview-marked | A page of a preview build without the preview banner | E6 |
| S-09 | credit-shown | A page, an image, an email or a download that shows a register's counts without that register's name, its credit, its link and the date of the data | E6 |
| S-10 | chart-has-table | A chart with no table of the same numbers on its page, or a table whose numbers are not the count file's | E6 |
| S-11 | chart-is-still | A chart image that holds a script, an animation, an event handler, a link, or a reference to anything outside the file | E6 |
| S-12 | disagreement-shown | A comparison on the page without one of its series, or a period in which the counts differ without the words that say so | E6 |
| S-13 | no-party-on-charts | The name of an operator, a model or a model's maker that any entry holds, in a chart image, on a chart's page, on the page where the registers disagree, or in an email | E13 |
| S-14 | attack-page-complete | An attack entry's page without what was affected, or with neither a link to the advisory for its published fix nor the words that no fix was found | E13 |

Checks S-09 to S-14 are new on 2026-11-22. S-04 stands as it was: no chart needs a script, so no page gets one.

As step E6 built them, four site checks reach a little further, or less far, than their rows say. S-01 covers the pages of a site without entries. Step E13 widens it to the pages of entries, as its row says. S-04 also refuses a `meta` element that sets a cookie, because the pages set no cookie. S-10 also refuses a chart image that charts a period still open when the data was fetched, because the image and its table must give the same numbers. S-12 also refuses a column of the comparison's table that is not one of its series. That is how it refuses counts added on the page. This paragraph was added on 2026-11-24, after step E6.

Step E6 built two more readings of site checks. S-01 also refuses a link, an image or a style sheet that names a file of the site that the build did not write. S-07 reads "a style that hides it" as any rule, in a page or in the style sheet, that hides text from sight: `display: none`, `visibility: hidden` or `collapse`, `opacity: 0`, `font-size: 0`, a negative `text-indent`, a `clip` or `clip-path`, a transparent colour, or a `scale(0)`. It reads "a comment that holds prose" as a comment that holds a word of two or more letters. This paragraph was added on 2026-11-26, after step E7.

Since 2026-12-01, for the design step, three site checks read the four images of each chart as they read the first. S-01 also reads the file that a `source` of a `picture` names, as it reads an image's. S-09 holds each of the four images to the register's name, credit, address and the date of the data, and holds a page that shows any of them to the credit. S-10 holds each of a chart's four images to the table on its page. S-11 already read every SVG file the build writes, the tab icon too. No check is new. This paragraph was added on 2026-12-01, for the design step.

A **preview build**, `python -m fleetrecord build --preview --out <folder>`, includes `draft` entries so the owner can read them as they would appear. Every page of it carries the banner from `pages/notices.toml` saying that the page is not published and not reviewed. A release build never includes a `draft` entry.

## Contracts and data formats

### Repository layout

```
data/
  record.toml          the record's name, its readers, the AI system it is compiled with
  fleets/F-001.toml    one file per fleet record
  adjacent/A-01.toml   one file per adjacent record
  attacks/X-001.toml   one file per attack entry
  methods/M-01.toml    one file per method
  guide/<key>.toml     one file per guide section, and guide/overview.toml
  changelog.toml       the change log
  registers/<key>.toml one file per source register
  counts/<register>/   dated count files, written by the fetch command
  fetches.toml         the fetch log
  charts/<key>.toml    one file per chart
  comparisons/<key>.toml  one file per comparison of registers
  updates.toml         one line for each two-weekly update and its one chart
pages/
  about.toml           the about page
  corrections-policy.toml
  contribution-policy.toml
  notices.toml         the lines every page carries
  updates.toml         the updates page and the sign-up, when there is one
  email.toml           the email's fixed words
fleetrecord/           the validator, the build and the other commands
tests/                 the test suite
tests/planted/         one folder per planted bad example
tests/planted-pages/   one folder per planted bad page
.github/workflows/pages.yml  the workflow that builds the site in the public repository and deploys it
```

`data/` and `pages/` are gated: any change to them needs the owner's approval (`CLAUDE.md`, "Approval gates").

Until 2026-11-24, after step E6, the layout above also listed `templates/`, for the page templates. The build writes its pages from Python, so there is no such folder. Since 2026-11-24, after step E6, it also lists `tests/planted-pages/`, which step E6 made. Since 2026-11-28, for step E8, it also lists `.github/workflows/pages.yml`, which step E8 wrote.

### Entries and IDs

| Kind of entry | ID | File |
| --- | --- | --- |
| Fleet record | `F-nnn`, three digits | `data/fleets/F-nnn.toml` |
| Adjacent record | `A-nn`, two digits | `data/adjacent/A-nn.toml` |
| Method | `M-nn`, two digits | `data/methods/M-nn.toml` |
| Attack entry, new on 2026-11-22 | `X-nnn`, three digits | `data/attacks/X-nnn.toml` |

- An ID is given when the entry's file is first committed. Each series is numbered in order from 1 with no gaps. The entries taken from the first drafts keep the IDs those drafts gave them.
- An ID is never reused and never renumbered. That holds when an entry is withdrawn, when two fleet records turn out to describe one fleet (both keep their IDs and each links to the other), and when a record turns out to belong to the other series (the old ID is withdrawn with a notice that names the new one).
- A withdrawn or suspended entry keeps its ID, its file and its page. The page shows a dated notice in place of the content.
- An entry that is never published keeps its ID too. A gap in the public numbering is an ID given to a case that was not published, and the about page says so.
- `F-000`, `A-00` and `M-00` are reserved for invented examples and tests. They are never given to a real entry. `X-000` is reserved in the same way.
- If a series runs out of numbers, the owner amends this spec. Existing IDs do not change.

A guide section has no ID of this kind. It is known by its key, written `guide/<key>` where an entry's ID would go.

### Conventions for every data file

- **TOML 1.0.0, UTF-8, one file per entry.** The file name is the ID. TOML is recommended because these files are read and corrected by a person: the [TOML 1.0.0 specification](https://toml.io/en/v1.0.0), opened on 2026-11-14, has comments, a date type, multi-line strings and arrays of tables. The data download is JSON, generated from the TOML, because programs read it.
- **Top-level fields come first,** before the first table header in the file.
- **Unknown fields are refused,** and so is a missing required field. A list that may be empty must still be present: an empty list says "none", and a missing one is an error.
- **A missing answer is never read as "no".** Every field that records whether something happened has a value that says it did not, such as `not_opened = "not_tried"` or `state = "not_sent"`.
- **Text is plain text.** No HTML and no Markdown. The build escapes everything.
- **Quotes are marked.** A field named `quote` holds words given as a source's own. Every other text field is the record's own wording. Whether a quote has been checked against the page's own words shows in the readings it rests on, and an entry is `publishable` only when every quote in it has been.
- **Figures are strings, never numbers,** so that "about", "more than" and "at least" stay attached.
- **Dates are TOML dates,** written `2031-04-10`. Where a source gives a less exact date, its words go in the matching `_text` field and no day is invented.
- **Keys inside an entry** are short and fixed: `s1`, `s2` for sources, `rd1` for readings, `c1` for claims, `r1` for responses, `at1` for attributions, and `p-` followed by a short name for parties. A key is unique within its entry and is never given to a different thing later.
- **Addresses appear in address fields only:** a source's `url`; in a register's file, `url`, `licence_url`, `terms_url` and `data_urls`; and in the fetch log, `addresses`. Since 2026-11-28, for step E8, the record file's `site_url` is an address field too. In a file under `pages/`, an address may also stand inside a link, as "Fixed page texts" says. No other field holds a web address with a path or a query.

### The record format

This is the format of a fleet record and of an adjacent record. An adjacent record has one field more, `not_a_fleet_because`.

Top-level fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | string | The entry's ID |
| `kind` | `fleet` or `adjacent` | Which series it belongs to |
| `name` | string | A short neutral name: the venue and what happened |
| `summary` | string | Two or three sentences saying what is reported and by whom. Written as a report of sources ("the finders report that..."), never as the record's own finding |
| `found_by` | list of strings | How the sighting was found, such as "public post listings" or "the platform's own detection" |
| `not_a_fleet_because` | string | Adjacent records only, and required there. Any hedge in the reason is kept, such as "by the operator's account" |
| `status` | a status | The headline status. See "Statuses" |
| `status_note` | string | One sentence saying which part has which status. Required when the core claims do not all share one status |
| `observed` | list of tables | When the activity is said to have happened. More than one item means the sources differ, and all are shown |
| `venues` | list of tables | Where it happened |
| `parties` | list of tables | Everyone the entry names |
| `sources` | list of tables | Everything the entry cites |
| `claims` | list of tables | What sources claim and what their evidence shows |
| `attributions` | list of tables | What any source says about who ran the agents or which model they were. May be empty |
| `infrastructure` | list of tables | Hosting, proxies and services the sources name. May be empty |
| `scale` | list of tables | Figures. May be empty |
| `responses` | list of tables | What each party has said or done in response. May be empty |
| `links` | list of tables | Links to other entries. May be empty |
| `caveats` | list of tables | Cautions the sources themselves give about their evidence. May be empty |
| `unverified` | list of tables | What nobody on the project has verified. May be empty |
| `publication` | table | Where the entry stands on the way to publication |

`observed` items: `text` (the dates in the source's words, such as "3 to 24 March 2031" or "from 8 July 2031"), optional `from` and `to` dates used only for sorting, and `sources`.

`venues` items: `description` (such as "a hobby forum"), and `party` when the venue is named.

`parties` items. A party is anyone the entry names, other than purely as the publisher of a source it cites. A finder is always a party, because the entry says what the finder's evidence shows.

| Field | Meaning |
| --- | --- |
| `key` | `p-` and a short name |
| `name` | The name as printed. For an office-holder, the office and never the person's name |
| `kind` | `organisation`, `author` (a person named as the published author of a source) or `office` |
| `roles` | One or more of `operator`, `model_maker`, `venue`, `infrastructure`, `finder`, `reviewer`, `responder`, and, since 2026-11-22, `vendor` (the maker or maintainer of something affected) |
| `author_of` | The sources this person wrote. Required when `kind` is `author` |

`sources` items:

| Field | Meaning |
| --- | --- |
| `key` | `s1`, `s2`, ... |
| `publisher` | Who published it |
| `authors` | The published authors' names, when the source gives them. Optional |
| `title` | The title as published. Optional |
| `url` | The public address. Required, except for a source of kind `reply` |
| `published` or `published_text` | The date of publication: a date, or the source's own words when no day is given. Exactly one of the two |
| `revised` | A list of dates on which the publisher changed or corrected the source, each with a `note`. Optional |
| `kind` | `first_report`, `follow_up`, `attribution_report`, `operator_statement`, `platform_statement`, `government_statement`, `review`, `press`, `aggregator`, `dataset`, `public_log` or `reply`, and, since 2026-11-22, `vendor_advisory` (the vendor's or the maintainer's own advisory) |
| `readings` | One item for each time a reader read the source. Required. Empty when nobody has opened it |
| `not_opened` | Why nobody opened it: `search_summaries_only`, `refused`, `unreadable` or `not_tried`. Required when `readings` is empty, and not allowed otherwise |
| `not_opened_note` | Anything more about that. Optional |
| `known_through` | The sources in this entry through which an unopened source is known |

Every source has an opened-or-not state: at least one reading, or a `not_opened` value, and never both.

`readings` items. A reading is one reader reading one source on one day in one way.

| Field | Meaning |
| --- | --- |
| `key` | `rd1`, `rd2`, ... |
| `by` | The reader's key from `data/record.toml`, which says whether the reader is a person or an AI agent |
| `on` | The date |
| `how` | `full_text`, `extracts` or `tool_summary` |
| `covered` | What the reading covered, in a few words: which passages the reader read, or which facts the tool's account gave |

How a source was read. The format keeps these apart, in the data and in the words the page prints:

| Value | What happened | What the page prints |
| --- | --- | --- |
| `full_text` | A reader read the whole text of the source | "read in full" |
| `extracts` | A reader opened the page and read extracts of its own words around search terms the reader chose | "extracts read around chosen search terms" |
| `tool_summary` | A reader read a summarising tool's account of the page, and not the page's own words | "read as a summarising tool's account, not in the page's own words" |
| `search_summaries_only` | Not opened. Known only from the summaries a search returned | "not opened: seen in search summaries only" |
| `refused` | Not opened. The page refused the reader | "not opened: the page refused the reader" |
| `unreadable` | Not opened. The text could not be read | "not opened: the text could not be read" |
| `not_tried` | Not opened. Nobody tried | "not opened" |

The first three are the values of a reading's `how`. The last four are the values of a source's `not_opened`. Beside each reading the page prints who read it, "by an AI agent" or "by a person" with the reader's label, and the date. A **reading of the page's own words** is a `full_text` or an `extracts` reading. A `tool_summary` reading is not one: the words read were the tool's.

What an item rests on. A claim, an attribution, a figure and a response each carry `rests_on`: the keys of the readings its wording depends on, and of no others. The list is empty when the item is known only through sources nobody has opened. From it the validator and the build work out, with no judgement, the **weakest reading** the item rests on, in this order from strongest to weakest: `full_text`, `extracts`, `tool_summary`, and no reading at all. A quote takes the weakest reading of the item it sits in. The page prints the weakest reading beside the item, and beside a quote that rests on anything weaker than a page's own words it prints "not checked against the page's own words".

A `draft` entry may rest on spot checks, on a summarising tool's accounts or on nothing, and the validator accepts it. What it must have before it is `publishable` is under "Before publication".

A source of kind `reply` is a party's reply to this record's own right-of-reply notice. It has no address. It holds only the words the party gave for publication, and its reader is the owner. How replies are shown is open question 11.

`claims` items:

| Field | Meaning |
| --- | --- |
| `key` | `c1`, `c2`, ... |
| `core` | `true` if the entry would not be in the record without this claim. See "Statuses" |
| `claim` | What the source claims |
| `quote` | Words given as the source's own, where they matter. Optional |
| `sources` | Who makes the claim |
| `shows` | What the source's evidence shows: what a reader can inspect there, and what that does and does not establish. Where the source offers nothing to inspect, this says so |
| `rests_on` | The readings the claim's wording depends on. Required. May be empty in a `draft` |
| `status` | The claim's status |
| `confirmed_by` | The responses that confirm it. Required when the status is `confirmed` |
| `disputed_by` | The responses that challenge it. Required when the status is `disputed`. A challenge from someone who is not otherwise in the entry is recorded as a response from a party with the role `responder` |
| `conflicts_with` | Other claims in this entry that say otherwise. The two are shown side by side |
| `attribution` | For a claim about who ran the agents or which model they were: the key of the attribution that holds the name and its basis. The claim's own text does not repeat the name. Optional |

`attributions` items. This is the only place an operator, a model or a model's maker may be named.

| Field | Meaning |
| --- | --- |
| `key` | `at1`, `at2`, ... |
| `kind` | `operator` (who ran the agents) or `model` (which model the agents were) |
| `named` | `true` if the item prints a name. `false` if it reports that a source points at someone without the record repeating who |
| `party` | The party named. Required when `named` is `true` and `kind` is `operator`. Not allowed when `named` is `false` |
| `model` | The model's name as the source gives it. Only when `kind` is `model` |
| `basis` | `operator_confirmation`, `finders_hedged_words` or `not_named` |
| `confirmed_by` | Required for `operator_confirmation`: a response from the named party itself, or from a party with the role `operator` in this entry |
| `quote` | Words given as the finders' own, with the hedge in them. Required for `finders_hedged_words`, optional otherwise |
| `text` | Required for `not_named`: what the source says, without the name |
| `scope` | The part of the activity the attribution covers, in the source's words, such as "some of the posts". Optional |
| `sources` | Where the attribution is made |
| `rests_on` | The readings the attribution's wording depends on. Required. May be empty in a `draft` |
| `read` | `first_hand`, `second_hand` or `unread`: whose words the reader read. Required when `named` is `true`. See the table of `read` values below |
| `evidence` | What it rests on. One or more of `operator_statement`, `platform_statement`, `self_identification`, `content`, `hosting`, `naming_artefact`, `shared_addresses`, `shared_targets`, `shared_tactics`, `timing`, `detector`, `benchmark_match`, `other` |
| `hosting_only` | `true` if the attribution rests on where the agents were hosted and on nothing more. Required. The page then prints "The evidence is hosting only" |
| `note` | Anything else the source says about its own certainty. Required when `evidence` includes `other` |

A name an agent gives itself is evidence of kind `self_identification`. It is never a basis on its own: the item's basis is the finders' own words about how far they trust it.

`infrastructure` items: `name` (the provider or service as the source names it), `party`, `kind` (such as "cloud hosting" or "scanning service"), `role` (what it was used for, by the source's account), `detail` (counts only, never an address) and `sources`.

`scale` items: `measure` (what is counted, such as "posts"), `figure` (the figure as the source states it, as a string), optional `detail`, `sources`, `rests_on` and `read`. Items with the same `measure` are conflicting or overlapping figures for one thing. All are kept and shown side by side.

`responses` items:

| Field | Meaning |
| --- | --- |
| `key` | `r1`, `r2`, ... |
| `party` | Who responded |
| `kind` | `statement`, `action` (something the party did, such as locking a page) or `none_reported` (no response is reported in the sources the entry cites) |
| `date` or `date_text` | When. Optional |
| `says` | What the party said or did, in the record's words |
| `quote` | Words given as the party's own. Optional |
| `read` | `first_hand`, `second_hand` or `unread`; `not_applicable` for `none_reported` |
| `sources` | Where the response is published or reported |
| `rests_on` | The readings the response's wording depends on. Required. May be empty in a `draft` |
| `if_verified` | For an `unread` response: what would change if it were verified. Optional |

`read` says whose words the reader read. It has the same meaning wherever it appears:

| Value | Meaning |
| --- | --- |
| `first_hand` | A reader read the party's own words on the party's own page, or the figure on the page where it first appears. Every reading the item rests on is of a page's own words |
| `second_hand` | A reader read an account of it and not the party's own words: another source's report, or a summarising tool's account of any page |
| `unread` | No reader read anything. It is known only from search summaries or hearsay, the item rests on no reading, and no status may rest on it |

Nothing is marked `first_hand` on a summarising tool's account. The validator refuses `first_hand` on an item whose weakest reading is a `tool_summary` or none, refuses `unread` on an item that rests on a reading, and refuses any other value on an item that rests on none. Whether a page is the party's own is an editorial statement that the owner reviews.

`links` items: `to` (another entry's ID), `relation` (how the two are related, in words, with any hedge kept, such as "possibly the same fleet; the finders say they cannot tell") and `sources`.

`caveats` items: `text` and `sources`. A caveat is a caution a source gives about its own evidence, or a mismatch between sources that a reader should know of, such as a headline that uses a word the report does not.

`unverified` items: `text`, optional `about` (the keys it concerns) and optional `if_verified`.

`publication` table:

| Field | Meaning |
| --- | --- |
| `state` | `draft`, `publishable`, `suspended` or `withdrawn` |
| `last_checked` | The date a reader last compared the entry with its sources. Required |
| `last_checked_by` | That reader's key. Required |
| `legal_view` | The date the owner received a lawyer's view that covers this entry. Absent until then. Only the date is recorded |
| `owner_signoff` | The date of the owner's sign-off. Absent until then |
| `signed_hash` | The content hash of what the owner signed. Written with `owner_signoff` by the sign-off command |
| `replies` | One item for each party in the entry: `party`, `state` (`not_sent`, `sent` or `replied`), and the dates `notice_sent` and `reply_received` when they apply. Required, and empty only when the entry names no party |
| `notice` | For a suspended or withdrawn entry: `date` and `text`, the dated notice the page shows |

The `publication` table is the only part of an entry that is not content. See "Corrections, change log and withdrawal" for the content hash. The file of a suspended or withdrawn entry holds `id`, `kind` and `publication` and nothing else, and so does the file of a `draft` entry in the public tree; the format checks allow for that.

`data/record.toml` holds the record's `name`, the owner's handle as `owner`, a `compiled_with` table (`system`, the AI system the record is compiled with, and `maker`, the company that makes it) and the list of `readers`. Each reader has a `key`, a `kind` (`person` or `ai`) and a `label` saying what kind of reader it is, such as "the owner" or "an AI session that compiled the first drafts". Apart from the owner, a reader who is a person is labelled by role and not by name. No reading is recorded as the owner's unless the owner made it. The field name `owner` was given on 2026-11-22, after step E2. Until then this paragraph gave the handle no field name. Since 2026-11-28, for step E8, the record file may also hold `site_url`, the site's address. The email gives the full address of each page it names under it, and the pages keep their relative links. It is the record file's one address field. A record file may leave it out, as it may leave out `fetch_agent`, and the email then gives each page as its path on the site.

An invented fleet record in this format:

```toml
# Invented example. Every party, source, figure and event here is made up.
id = "F-000"
kind = "fleet"
name = "Automated questions on Example Forum"
summary = "The Example Collective reports that automated agents posted several thousand questions to a hobby forum over three weeks. The forum is reported to have confirmed the posts. The Collective suggests who ran the agents and says it cannot show it."
found_by = ["the forum's public post listings"]
status = "confirmed"
links = []
caveats = []

[[observed]]
text = "3 to 24 March 2031"
from = 2031-03-03
to = 2031-03-24
sources = ["s1"]

[[observed]]
text = "late February to March 2031"
sources = ["s3"]

[[venues]]
description = "A hobby forum"
party = "p-forum"

[[parties]]
key = "p-forum"
name = "Example Forum"
kind = "organisation"
roles = ["venue"]

[[parties]]
key = "p-collective"
name = "The Example Collective"
kind = "organisation"
roles = ["finder"]

[[parties]]
key = "p-cloud"
name = "Example Cloud"
kind = "organisation"
roles = ["infrastructure"]

[[parties]]
key = "p-labs"
name = "Example Labs"
kind = "organisation"
roles = ["operator"]

[[sources]]
key = "s1"
publisher = "The Example Collective"
title = "Automated questions on a hobby forum"
url = "https://collective.example/reports/forum-questions"
published = 2031-04-02
kind = "first_report"

[[sources.readings]]
key = "rd1"
by = "ai-compiler"
on = 2031-04-10
how = "extracts"
covered = "the passages on the dates, the count of posts and who ran the agents"

[[sources]]
key = "s2"
publisher = "Example Forum"
title = "A note on recent posts"
url = "https://forum.example/notices/recent-posts"
published = 2031-04-05
kind = "platform_statement"
readings = []
not_opened = "refused"
known_through = ["s3"]

[[sources]]
key = "s3"
publisher = "Example Daily"
title = "Forum swamped by automated questions"
url = "https://daily.example/2031/04/forum-questions"
published = 2031-04-06
kind = "press"

[[sources.readings]]
key = "rd2"
by = "ai-researcher"
on = 2031-04-10
how = "tool_summary"
covered = "the tool's account of the forum's statement and of the count of posts"

[[claims]]
key = "c1"
core = true
claim = "The Example Collective says automated agents posted about 4,000 questions to the forum."
sources = ["s1"]
shows = "The report links the forum's public post listings, which show the posts and when they were made. They do not show what made them."
rests_on = ["rd1"]
status = "confirmed"
confirmed_by = ["r1"]

[[attributions]]
key = "at1"
kind = "operator"
named = true
party = "p-labs"
basis = "finders_hedged_words"
quote = "we think it likely, but cannot show, that these were Example Labs agents"
scope = "some of the posts"
sources = ["s1"]
rests_on = ["rd1"]
read = "first_hand"
evidence = ["timing", "hosting"]
hosting_only = false

[[infrastructure]]
name = "Example Cloud"
party = "p-cloud"
kind = "cloud hosting"
role = "Most of the posts came from its address ranges, by the finders' account."
detail = "61 addresses, by the finders' count"
sources = ["s1"]

[[scale]]
measure = "posts"
figure = "about 4,000"
sources = ["s1"]
rests_on = ["rd1"]
read = "first_hand"

[[scale]]
measure = "posts"
figure = "more than 6,000"
sources = ["s3"]
rests_on = ["rd2"]
read = "second_hand"

[[responses]]
key = "r1"
party = "p-forum"
kind = "statement"
date = 2031-04-05
says = "The forum is reported to have confirmed the posts and to have removed them."
read = "second_hand"
sources = ["s2", "s3"]
rests_on = ["rd2"]

[[responses]]
key = "r2"
party = "p-labs"
kind = "none_reported"
says = "No response from Example Labs is reported in the sources this entry cites."
read = "not_applicable"
sources = ["s1", "s3"]
rests_on = ["rd1", "rd2"]

[[unverified]]
text = "The forum's own statement has not been opened. It is known through a summarising tool's account of one press report."
about = ["s2", "r1"]

[[unverified]]
text = "The press report's count of posts has not been read in the report's own words."
about = ["s3"]

[publication]
state = "draft"
last_checked = 2031-04-10
last_checked_by = "ai-compiler"

[[publication.replies]]
party = "p-forum"
state = "not_sent"

[[publication.replies]]
party = "p-collective"
state = "not_sent"

[[publication.replies]]
party = "p-cloud"
state = "not_sent"

[[publication.replies]]
party = "p-labs"
state = "not_sent"
```

What the example shows. The claim and what its evidence shows are separate fields. The operator is named only inside an attribution, in the finders' hedged words, and nowhere else in the entry. The two counts of posts stay side by side. Each item points to the readings it rests on. The finders' report was read as extracts of its own words, so what rests on it alone is marked first-hand. The press report was read only as a summarising tool's account, so the second count and the forum's confirmation are marked second-hand, and the weakest reading behind each is that account. The entry is a valid `draft`. It could not be `publishable` as it stands: a figure, and the response that confirms its core claim, rest on a tool's account, and the validator would refuse it until a reader has read those passages in a page's own words. The press publisher is a source and not a party.

### Statuses

A status sits on each claim. The four statuses and their meanings are those of the record's first draft:

| Status | Meaning |
| --- | --- |
| `confirmed` | The operator or the affected platform has confirmed it on the record |
| `reported` | A named group published evidence that others can inspect; nobody has confirmed it |
| `disputed` | A credible published challenge to the claim exists |
| `unconfirmed` | Press, anonymous sources or a single unverifiable find only |

Rules for a claim's status:

- `confirmed` needs `confirmed_by`: at least one response from the operator or the affected platform whose `read` is `first_hand` or `second_hand`. An `unread` response confirms nothing. Where the affected platform's own disclosure is the source of a claim, that disclosure is also recorded as the platform's response, and `confirmed_by` points to it.
- Where every confirming response was read second-hand, the status stands and the page prints it as "Confirmed (confirmation read second-hand)". Where the weakest reading behind the confirmation is a summarising tool's account, the page says that as well, and the entry cannot be `publishable` until the confirmation has been read in a page's own words. Open question 10 asks whether a claim confirmed only second-hand may be published as confirmed at all.
- `disputed` needs `disputed_by`: the response that makes the challenge. Whether a challenge is credible is the owner's judgement.
- Whether a status fits its definition is review-only. That its required references exist is mechanical.

How the headline status follows from the claims. A claim is **core** if the entry would not be in the record without it: as a rule, that the event happened, and that AI agents carried it out in the way the first report says. Scale, what was reached, and who the operator was are not core unless the first report is about exactly that. Which claims are core is an editorial judgement that the owner reviews. Given that marking, the headline is computed:

1. If any core claim is `disputed`, the headline is `disputed`.
2. Otherwise the headline is the weakest status among the core claims, in the order `confirmed`, `reported`, `unconfirmed`.
3. If the core claims do not all share one status, `status_note` must say in one sentence which part has which status.

The stored `status` field must equal the computed value. An invented hard case: a weather data service confirms that its search was flooded for two days. A research group says it believes the flood came from one laboratory's agents, and the laboratory has published a statement that the traffic was not its own. The claim that the flood happened is `confirmed`, the claim about what was behind it is `disputed`, both are core, and so the headline is `disputed`, with the note "The flood is confirmed; what was behind it is disputed." A confirmed detail never lifts a headline: an entry whose core claim is `reported` stays `reported` even if a platform has confirmed one side fact.

A method has no status. It carries an evidence line instead.

What a status change needs, once an entry is in the change log:

- a reading of the page's own words, which is a `full_text` or an `extracts` reading, that covers the fact the change rests on and is dated on or before the change. A summarising tool's account is not enough. The reading must be one that the changed claim, or the response that confirms or disputes it, rests on; and
- a change-log line that names that reading.

That the reading exists, is of the right kind and is pointed to is mechanical. That it really covers the fact rests on the owner's read.

Before an entry is in the change log, the same rule holds as a rule for builder sessions: a fact in an entry changes only with a source someone has read, and the entry says how it was read.

### The methods guide

The guide is made of methods and sections.

A method file, `data/methods/M-nn.toml`:

| Field | Meaning |
| --- | --- |
| `id` | The method's ID |
| `kind` | `method` |
| `method` | What was done, in one line that says what a service operator would call it, never how to do it |
| `seen_in` | The fleet and adjacent records it was seen in. At least one |
| `evidence` | The evidence line: how many reports and finder groups describe it, and any confirmation, such as "one report; the affected platform partly confirmed" |
| `unverified` | What nobody on the project has verified about it. May be empty |
| `publication` | As for a fleet record |

A method's page lists the sections that cover it. A method being listed says nothing about who used it, and the guide's index says so.

A section file, `data/guide/<key>.toml`. The first draft groups its signs by the kind of service a reader runs, not by method, and one method can appear under several kinds of service. The format keeps that grouping.

| Field | Meaning |
| --- | --- |
| `key` | The section's key |
| `kind` | `guide_section` |
| `audience` | Who the section is for, such as "If you run a public forum" |
| `order` | The section's place in the guide |
| `methods` | The methods the section covers. At least one. Every method belongs to at least one section |
| `signs` | What a service operator would see |
| `others_did` | What other service operators did, and what is reported to have followed |
| `unverified` | May be empty |
| `publication` | As for a fleet record |

`signs` items: `text`; `basis`, which is `reported` (a source describes it) or `inferred` (the compilers worked it out from what the sources describe); optional `basis_note`, such as "by the finders" or "one case"; optional `inferred_part`, naming the part of a reported sign that is inferred; and optional `methods` and `records`, naming the methods and entries the sign belongs to where the sources make that clear.

`others_did` items: `text`, and optional `methods` and `records`.

`data/guide/overview.toml` has the `kind` `guide_overview` and holds what the guide says before its sections: `cautions` (what a reader should know first, each a `text`), `common` (the points the methods have in common, each a `text` with an optional list of `records`), `unverified` and `publication`. The first draft's notes on where other catalogues of techniques fit are not part of this format; whether they are published goes with open question 6.

Rules for the guide:

- Every page of it carries the untested label: no sign has been tested against real traffic, and none is ready to use as a detection rule. If a sign is ever tested, how that is shown is a change to this spec.
- It never says how a method is carried out. It describes what a service operator can observe and what service operators did. No command, request, payload, address, key or step-by-step account appears in it.
- It names no party. A service is described by its kind ("one college", "a public data service"). The records a method links to carry the names, with their bases.

An invented method and section:

```toml
# Invented example. The method and the record it points to are made up.
id = "M-00"
kind = "method"
method = "Questions posted in bulk to a public forum to collect answers"
seen_in = ["F-000"]
evidence = "One report; the forum's statement read second-hand"
unverified = []

[publication]
state = "draft"
last_checked = 2031-04-10
last_checked_by = "ai-compiler"
replies = []
```

```toml
# Invented example. The signs are made up.
key = "forums"
kind = "guide_section"
audience = "If you run a public forum"
order = 1
methods = ["M-00"]
unverified = []

[[signs]]
text = "Many new accounts in one day that each post a single question and never return."
basis = "reported"
methods = ["M-00"]

[[signs]]
text = "Posts spread evenly through the night by the forum's own clock."
basis = "inferred"
basis_note = "The finders had no logs from the forum itself."

[[others_did]]
text = "The forum is reported to have removed the posts by hand. The report does not say whether that ended the activity."
records = ["F-000"]

[publication]
state = "draft"
last_checked = 2031-04-10
last_checked_by = "ai-compiler"
replies = []
```

### Corrections, change log and withdrawal

**Content and its hash.** An entry's content is everything in its file except the `publication` table. The content hash is the SHA-256 digest, in lowercase hexadecimal, of the content written as JSON with keys sorted, `,` and `:` as the separators with no spaces, characters outside ASCII left as they are, and dates written `YYYY-MM-DD`, encoded as UTF-8. In Python this is `json.dumps` with `sort_keys=True`, `separators=(",", ":")` and `ensure_ascii=False`, then `hashlib.sha256(...).hexdigest()`; both are described on the pages linked under "Stack". The hash changes when the content changes and not when a comment or the layout of the file does. Guide sections are hashed the same way.

**Sign-off.** `python -m fleetrecord signoff <id>` shows the owner the entry and writes `owner_signoff` and `signed_hash`. A sign-off is good only while `signed_hash` equals the content hash, so any later change to the content needs a new one. The hash shows that the content has not changed since the sign-off was recorded. It does not show who recorded it. That rests on the approval gate: only the owner approves a change under `data/`.

**The change log.** `data/changelog.toml` is a list of lines. An entry enters the log when its text is first fixed and signed, before the lawyer's view, the notices and publication. From then on every change to its content needs a line. The public change log therefore shows that changes were made before publication as well as after. It never shows what an entry said before it was published.

| Field | Meaning |
| --- | --- |
| `n` | A running number from 1, never reused |
| `date` | The date of the change |
| `item` | The entry's ID, or `guide/<key>` |
| `kind` | `entered`, `published`, `correction`, `update`, `suspended`, `restored` or `withdrawn` |
| `summary` | What changed, in a sentence a stranger can follow. Before the item's `published` line the command writes it and nobody else does |
| `changed` | The kinds of thing that changed, from the fixed list below. Required on a `correction` or an `update` before the item's `published` line. Optional after it |
| `was`, `now` | For a `correction` after the item's `published` line: what the entry said and what it says now. Never present before it |
| `was_withheld` | For a `correction` after publication whose old text must not be repeated (it named a person, held an address or a credential, or is covered by a legal notice): `true`, and `was` then says only what kind of thing was removed |
| `raised_by` | For a `correction` or an `update`: where the change came from, as a category and never a name: `owner_recheck`, `named_party`, `reader`, `new_source` or `legal_review` |
| `status_reading` | For a line that changes any status: the key of the reading the change rests on |
| `lawyer_reviewed` | For a line that ends a suspension: the date of the lawyer's review |
| `hash` | The entry's content hash after the change. Written by the command |
| `statuses` | The headline status and each claim's status after the change. Written by the command |

The kinds:

| Kind | When |
| --- | --- |
| `entered` | The entry's first line: its text is fixed and signed |
| `published` | The entry first appears on the public site |
| `correction` | The entry said something wrong, and now does not |
| `update` | The world moved: a new source, a new response, a new reading |
| `suspended` | The entry is taken down while a legal notice is reviewed |
| `restored` | A suspended entry is put back, unchanged or corrected |
| `withdrawn` | The entry is taken down for good |

**Before publication, no old wording.** The change log is public. What an entry said before it was published is not: nobody outside has seen it, and a party may just have corrected it. So before an item's `published` line:

- a `correction` or an `update` line carries `changed`, one or more of the kinds below, and has no `was` and no `now`;
- its `summary` is written by the command from `changed` and holds nothing else: the words "Before publication: changed", then the words below for each kind, joined by "; ", then a full stop;
- the summary of an `entered` line is "Text fixed and signed." and the summary of a `published` line is "First published."

| `changed` | The words the command writes |
| --- | --- |
| `name` | a name or description of a party or venue |
| `attribution` | an attribution or its basis |
| `figure` | a figure or its qualifier |
| `date` | a date |
| `quote` | a quotation |
| `claim` | the wording of a claim or of what its evidence shows |
| `response` | a party's response |
| `source` | a source or how it was read |
| `status` | a status |
| `removal` | something that was removed |
| `other` | something else |

What the validator can see is the shape: that such a line has `changed`, has no `was` and no `now`, and has exactly the summary the command writes. What it cannot see is whether `changed` names the kind of thing that really changed. That rests on the owner's read. The rule covers `update` lines as well as `correction` lines, because free text in either could repeat the old wording as easily.

How the log is generated. Nobody writes a line by hand. `python -m fleetrecord log <id> --kind <kind>` refuses to run unless the entry's sign-off is good, then appends a line with the next number, the content hash and the statuses. Before the item's `published` line it takes `--changed` and writes the summary itself. After it, it takes `--summary`, and for a correction `--was` and `--now`; those words are a person's or an AI session's, reviewed by the owner like any change under `data/`. A `suspended` or `withdrawn` line needs no sign-off, because the content it would cover is gone; running the command for one is the owner's act. The corrections page and the change-log page are generated from this file and from nothing else.

How the log is checked. The validator refuses:

- an entry in the log whose content hash differs from the `hash` of its latest line: this is a changed entry with no change-log line;
- an entry in the state `publishable` that has no line in the log;
- numbers that are not consecutive from 1, dates that go backwards, a date in the future, or an `item` that does not exist;
- an entry whose first line is not `entered`;
- a `correction` after the item's `published` line without `was` and `now`;
- a `correction` or an `update` before the item's `published` line that holds `was` or `now`, lacks `changed`, or has any summary but the one the command writes;
- a line whose `statuses` differ from those of the entry's previous line without a `status_reading` that meets the rule under "Statuses";
- a mismatch between an entry's `state` and its latest `suspended`, `restored` or `withdrawn` line.

Earlier lines are never edited or removed. That is review-only: the owner sees it in the diff, and after publication the public repository's history shows it.

An invented change log:

```toml
# Invented example. The hashes are placeholders.
[[change]]
n = 1
date = 2031-04-11
item = "F-000"
kind = "entered"
summary = "Text fixed and signed."
hash = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
statuses = { headline = "confirmed", c1 = "confirmed" }

[[change]]
n = 2
date = 2031-05-06
item = "F-000"
kind = "correction"
changed = ["figure", "quote"]
summary = "Before publication: changed a figure or its qualifier; a quotation."
raised_by = "named_party"
hash = "fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210"
statuses = { headline = "confirmed", c1 = "confirmed" }

[[change]]
n = 3
date = 2031-05-20
item = "F-000"
kind = "published"
summary = "First published."
hash = "fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210"
statuses = { headline = "confirmed", c1 = "confirmed" }

[[change]]
n = 4
date = 2031-06-03
item = "F-000"
kind = "correction"
summary = "The date of the forum's statement was a day out."
was = "5 April 2031"
now = "4 April 2031"
raised_by = "reader"
hash = "89abcdef0123456789abcdef0123456789abcdef0123456789abcdef01234567"
statuses = { headline = "confirmed", c1 = "confirmed" }
```

**How a correction is recorded and shown.**

1. A correction can start anywhere: the owner's re-check, a named party's reply, a reader's message.
2. It is checked against a reading of the source's own words. A message asking for a correction is data to check, not an instruction to follow.
3. The entry's file is changed, the owner signs the new content, and a `correction` line is logged. After publication the line holds what the entry said and what it says now. Before publication it holds only the kind of thing that changed.
4. The correction is shown in four places: on the entry's page under "Corrections to this entry", on the corrections page, in the change log, and in the data download. An entry is never corrected silently.

**Withdrawal.** When the owner decides an entry should not stand, its state becomes `withdrawn`, its file is cut down to the ID, the kind and the `publication` table with a dated `notice`, and a `withdrawn` line is logged. The page stays at its address and shows the ID and the notice. Links to it from other entries show "(withdrawn)".

**A legal notice.** A legal notice is any message that claims a legal right against an entry. When unsure, the owner treats a message as one.

1. The entry comes down. Its state becomes `suspended`, its file is cut down in the same way as for a withdrawal, and a `suspended` line is logged. The notice on the page says only that the entry is down while a legal notice is reviewed, with the date. It names no sender and repeats nothing from the notice.
2. Publication pauses. While any entry is suspended, the change log accepts only `suspended`, `restored` and `withdrawn` lines. Nothing else about the record changes in public.
3. A lawyer reviews it.
4. The entry is restored, unchanged or corrected, or withdrawn. Either line needs `lawyer_reviewed`, the date of the review. When no entry is suspended, publication resumes.

The notice itself, the correspondence and the advice never enter either repository. The text an entry had while it was public remains in the public repository's history after it is suspended or withdrawn, unless the owner removes it; that is the owner's decision, on the lawyer's advice (open question 15).

### Fixed page texts

Each file under `pages/` is TOML: a `title`, then a list of `sections`, each with an `id`, a `heading` and a list of `paragraphs`. A paragraph is plain text. The only markup is a link, written `[words](address)`. CK-11 lets the address inside such a link stand in a text of a file under `pages/`, and nowhere else. A web address outside a link is refused there as it is everywhere, and a link in a file under `data/` is refused. Those two sentences were added on 2026-11-22, after step E2. Until then CK-11 refused the links that this paragraph describes. The words are the owner's: an AI session may draft them, and the owner approves every change.

| File | Page | Required content |
| --- | --- | --- |
| `pages/about.toml` | About | The sections listed under "What the about page must say" |
| `pages/corrections-policy.toml` | Top of the corrections page | How a correction is asked for, checked, logged and shown; what happens on a legal notice |
| `pages/contribution-policy.toml` | How to report or correct | What the record accepts and the route for sending it, with the `contact` the owner chooses. As this spec stands, it accepts corrections to its entries and takes no first-hand reports. As step E7 built it, `contact` is the `id` of a section of this file. The build names that section as missing until the owner chooses the contact. Those two sentences were added on 2026-11-26, after step E7. On 2026-11-28 the owner chose the contact: a new email address made only for the study, which the owner creates. The address is not known yet, so the section `contact` is still missing. Those two sentences were added on 2026-11-28, for step E8. On 2026-12-01 the owner chose a contact for the time until the address exists. Asked "Until the address exists, use the repository's GitHub issues as the contact?", with the options "Use issues for now" and "Wait for the address", the owner answered "Use issues for now". So until the study's address exists, the contact is the public repository's issues on GitHub. The address replaces it when it exists. Since then the section `contact` is there. It names the repository in words, with no link, because CK-10 refuses the address of its issues. An AI builder session (Claude) wrote those sentences in on 2026-12-01, from the orchestrator session's account of the owner's decision |
| `pages/updates.toml` | Updates | Whether a sign-up is open and, if so, where it leads |
| `pages/email.toml` | The email | The email's fixed words: its opening line, the standing lines, and how to stop receiving it. New on 2026-11-22. As step E7 built it, the email command finds each by its section's `id`: `opening`; `not_real_time`, `not_security_advice` and, since 2026-11-26, after step E7, `ai_help`, the three standing lines that "The email" lists; and `stop`. The command names a missing section in its place, and exits 1. Those three sentences were added on 2026-11-26, after step E7 |
| `pages/notices.toml` | Every page | Seven lines, each a key with a text: `not_real_time`, `not_security_advice`, `no_attribution`, `ai_help`, `untested` (methods guide pages), `maker_named` (entry pages that name the company that makes the AI system the record is compiled with) and `preview` (preview builds). Each line is a section of the file, as in every file under `pages/`, and its `id` is the line's key. Its text is the section's paragraphs, joined by a space. Those two sentences were added on 2026-11-24, after step E6 |

Where a page needs a fixed page text that does not exist, the build still writes every page. It puts a line that names the missing text in the text's place, and exits 1. So a build exits 0 only when every page has every text it needs. This paragraph was added on 2026-11-24, after step E6, from what step E6 built.

As step E7 built them, CK-16 and CK-21 do not refuse a root that has no `pages/notices.toml` or no `pages/about.toml`. The build names each text it lacks and exits 1, as the paragraph above says. CK-21 refuses a required section that holds no words, as if it were missing, as CK-16 refuses an empty line. This paragraph was added on 2026-11-26, after step E7.

### The data download

`/data/record.json` is generated by the build from the same files as the pages. It holds the content of every published entry and guide section, the stub of every suspended or withdrawn one, the whole change log, and the date of the latest change. From each `publication` table it takes the state, the last-checked date and reader, the sign-off date and the reply states. It holds nothing from a `draft` entry. It also holds every register's file, with its credit, and the count files of every register used for data, each under its register's own licence. Anyone can rebuild the pages from the public repository and compare.

The data page states the licences, as the owner's decision of open question 2 asks. This spec gives the data page no fixed page text. So, as step E7 built it, the build's own code writes those words. They say that the study's own words are under CC BY 4.0, with a link to the licence's deed that open question 2 cites, and that each register's counts stay under that register's own licence. The owner approves those words as part of the code. This paragraph was added on 2026-11-26, after step E7.

### The public tree

The working repository is private and stays private. What is published is the **public tree**, written by `python -m fleetrecord export --out <folder>`: every tracked file of the working repository as it stands, except that an entry or guide section still in the state `draft` is written as a stub that holds its `id` or `key`, its `kind` and its state, and nothing of its text.

At the first publication the public tree is the first commit of a new public repository. Each later update is one more commit of the public tree. Nothing reaches the public repository any other way, so no `draft` text and no wording an entry had before it was published ever reaches it.

The change log goes whole, including the lines of entries that are not yet published. Those lines hold a date, a kind, the kinds of thing that changed, a hash and the statuses, and no wording of the entry. The pages mark such an ID as not yet published.

As step E8 built it, a tracked file is one that git lists for the working repository, and the repository's own top folder is the root. Each file goes into the tree as it stands in the working tree, so a change that is not committed goes in too. The export writes into an empty folder outside the repository. A file under an entry's or a guide section's folder whose state cannot be read stops it before it writes anything. Until step E9 builds the format of an entry, a tree that holds the stub of an entry does not pass `validate`, so the export exits 1 for it. This paragraph was added on 2026-11-28, for step E8.

A draft event on the timeline is written as a stub too, as a draft entry is. Step T6 builds that, before step T7 writes the first real events. Until then the export writes as stubs only the drafts in the folders of entries and of the guide, and a draft event would be written whole. No real event exists yet. This paragraph is the owner's answer 4, after step T3, 2026-12-05.

### Registers

*New on 2026-11-22. Approved by the owner the same day.*

One file per source register, `data/registers/<key>.toml`. Which registers are used is the owner's decision. The owner decided open question 17 on 2026-11-23 and chose six registers, and each has a file under `data/registers/`. Every example below is invented. Until that decision this paragraph said that the repository names no real register until the owner has chosen one.

| Field | Meaning |
| --- | --- |
| `key` | A short name for the register, used in file names and page addresses |
| `kind` | `register` |
| `name` | The register's name, as its publisher writes it |
| `publisher` | Who keeps and publishes it |
| `url` | The register's public address |
| `records` | What the register lists, in one sentence, in its own terms |
| `use` | `data` (its counts are used), `linked_only` (it is named and linked, and nothing is copied from it) or `left_out` (it asked to be left out) |
| `left_out_on` | The date the register asked to be left out. Required when `use` is `left_out` |
| `licence` | The name of the licence its data is under, or `none stated` |
| `licence_url` | The address of the licence text, or `none` when no licence is stated. The value `none` was added on 2026-11-22, after step E2 |
| `open_licence` | `true` if that licence lets anyone copy and reuse the data. `false` if it does not, or if none is stated |
| `terms_url` | The address of the register's own terms of use, or `none` when it publishes none. Where the register's data sits on another party's host, that host's terms are not given here. They are recorded as readings of terms, as the register files of step E4 do. The word "own", and the two sentences before this one, were added on 2026-11-23, after step E4 |
| `credit` | The credit its licence asks for, in the words the licence or the register gives. Printed wherever its data appears. It holds words only. Where a licence asks for a link, the page prints it from an address field of this file. Whether it may hold a web address was open question 27, added on 2026-11-22, after step E2. The owner decided it so on 2026-11-23 |
| `note` | A line in the study's own words, such as a line that says the register is not about AI. Every page that names the register shows it beside the register's name, and the data download carries it as a field of this file. It names no operator, and says nothing about who keeps the register. Optional. When it is given it is not empty: CK-27 refuses an empty note. Added on 2026-11-24, after step E6 |
| `fetch_allowed` | `true` if neither the licence nor the terms forbid fetching the data with a program. Required when `use` is `data` |
| `data_urls` | The addresses the fetch command reads. Required when `use` is `data` |
| `format` | `csv` or `json`: the form the data comes in. Required when `use` is `data` |
| `items_key` | The key of the list that holds the register's items, where a JSON copy's top level is a table. Optional, and allowed only beside `format = "json"`. A plain key: letters, digits, hyphens and underscores. Without it, a JSON copy's top level is the list itself. Added on 2026-11-23, after step E4 |
| `readings` | The readings of the licence and of the terms |
| `series` | What is counted. Required when `use` is `data` |
| `copied` | The register's column for each thing that "Timeline point 4" lists: a table with the keys `identifier`, `dates`, `precision`, `kind`, `sources` and `ai`. `dates` and `sources` each give a list of one or more columns, and each other key gives one column. `identifier` and `dates` are needed. A key is left out where the register has no such column. The fetch copies these columns and no other, into a file of copied fields beside each count file. Optional. TL-08 refuses any other key, and the table on a register whose `use` is not `data`. Added on 2026-12-07 by step T5, as step T5's reading. The orchestrator session chose this table that day, because no register's file named those columns. The owner decides on it at the merge of step T5 |

`readings` items. The reading of a licence or of terms is recorded like any other reading: `key`, `of` (`licence` or `terms`), `by` (a reader from the record file), `on`, `how` and `covered`, with the same meanings as for a source.

`series` items: `key`; `label` (what the register calls the thing counted); `definition` (what the register says it counts, in a sentence); `date_field` (the field of the register's data that dates an item); and `where`, a list of conditions an item must meet to be counted, each a `field` and the value it `equals`. An empty `where` counts every item.

Rules for registers:

- **Licence and terms first.** A register is used for data only if its licence is open, its licence and its terms have each been read in full by a reader the record file lists, and what they say is written down in its file. Those readings come before the first fetch. Before each update, a reader reads each data register's licence and terms again in full, and the register's file records the readings. For the update of 2026-12-03 those readings came after the fetch and before the publication, because the owner's answer came after the fetch. Those two sentences are a correction of 2026-12-03, for the first update.
- **Linked, not copied.** A register with no open licence is `linked_only`. It is named and linked. It has no count file and no chart.
- **No licence stated.** `licence` is `none stated` exactly when `licence_url` is `none`, and `open_licence` is then `false`. So a register that states no licence is never used for data. CK-39 refuses a file that breaks this. This rule is a proposal of the AI builder session that drafted the corrections of 2026-11-22, after step E2. It is the smallest rule that session found for a fault step E2 reported: `licence = "none stated"` beside `open_licence = true` passed every check. The owner kept this rule on 2026-11-23, when approving the corrections. An AI builder session wrote that in from the orchestrator session's account of it.
- **Left out on request.** A register that asks to be left out becomes `left_out` that day. Its count files are removed from the working tree, no fetch of it follows, and the registers page says it is left out at its own request. The request itself is correspondence and stays out of the repository.
- **Credited wherever its data appears:** beside every chart, above every table of counts, in the email and in the data download.
- **No operator.** A register's file, its series and their labels name no operator, no model and no model's maker. A series whose label does so is not used.
- **Nothing of the study's own about the publisher.** A register's file says what the register's own pages say about the register, and nothing else about who keeps it.

An invented register:

```toml
# Invented example. The register, its publisher, its licence and its addresses are made up.
key = "example-incidents"
kind = "register"
name = "Example Incident Register"
publisher = "Example Institute"
url = "https://register.example/"
records = "Security incidents reported to the Example Institute, one row for each incident."
use = "data"
licence = "Example Open Data Licence 1.0"
licence_url = "https://register.example/licence"
open_licence = true
terms_url = "https://register.example/terms"
credit = "Contains data from the Example Incident Register, Example Institute, under the Example Open Data Licence 1.0."
fetch_allowed = true
data_urls = ["https://register.example/data/incidents.csv"]
format = "csv"

[[readings]]
key = "rd1"
of = "licence"
by = "ai-compiler"
on = 2031-04-20
how = "full_text"
covered = "the whole licence text"

[[readings]]
key = "rd2"
of = "terms"
by = "ai-compiler"
on = 2031-04-20
how = "full_text"
covered = "the whole terms page, including what it says about automated access"

[[series]]
key = "all"
label = "All incidents"
definition = "Every incident the register lists, dated by the day it was reported to the register."
date_field = "reported"
where = []

[[series]]
key = "ai-agent"
label = "Incidents tagged AI agent"
definition = "Incidents that the register's own editors tagged as involving an AI agent."
date_field = "reported"
where = [{ field = "tags", equals = "AI agent" }]
```

### Fetching and counts

*New on 2026-11-22. Approved by the owner the same day.*

**The fetch command.** `python -m fleetrecord fetch <register>` is the only part of the project that touches the network. The validator, the build, the site check, the export and the tests never open a connection. The tests run with the network blocked, and a test fails if any other module of the package imports a module that opens connections.

A fetch is one run against one register. In this order, the command:

1. refuses unless the register's `use` is `data`, its licence is open, its licence and its terms each have a `full_text` reading, and `fetch_allowed` is `true`;
2. *(withdrawn on 2026-11-23, after step E5)* refused a fetch if the fetch log showed a fetch of that register less than 24 hours ago. The owner removed that limit. The step keeps its number, so that the steps after it keep theirs;
3. reads the robots file of the host of each address in `data_urls`, and stops if any of those files cannot be read, or does not allow the command's own user agent to fetch an address on its host. It does not stop for a host that has no robots file, which is a host whose server answers the request for that file with status 404 or 410;
4. fetches each address in `data_urls` once, and nothing else;
5. counts by the register file's `series`, and writes one dated count file. Since step T5, where the register's file gives a `copied` table, it also writes a file of copied fields beside the count file, from the same copy. It writes both files or neither. That is step T5's reading of 2026-12-07;
6. appends one line to the fetch log.

Step 3 was corrected on 2026-11-22, after the owner approved this revision. It first read one robots file for the register. A robots file belongs to a host, and a data address can sit on another host than the register's own page. So the command reads one robots file for each host that `data_urls` names. The fetch log's `robots_hosts` field and check CK-45 were corrected with it.

Step 3 was corrected a second time on 2026-11-22, after step E2. It did not say what the command does when a robots file cannot be read. Now the command stops, fetches no address, and writes a line in the fetch log that names the host under `robots_unread`. A robots file cannot be read when the server neither returns it nor answers that there is none: the server answers with another error, or does not answer. That sentence was reworded on 2026-11-23, after step E3. Until then it also counted a server that answers that there is none, and the third correction, below, took that case out. The command asks for the robots file of every host before it stops, so the line names every host. [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.txt), opened on 2026-11-22 a second time for this correction, keeps two cases apart, under the headings '"Unavailable" Status' and '"Unreachable" Status'. Where the server's answer shows that the file is unavailable, which in HTTP is a status code from 400 to 499, it says a crawler may access any resource on the server. Where the file is unreachable because of a server or network error, it says the crawler must assume that everything is disallowed. As this second correction stood, the command stopped in both cases. That was stricter than the RFC in the first case, and a register whose data sits on a host with no robots file was not fetched. Those two sentences were put in the past on 2026-11-23, after step E3, because the third correction changed what they say. The fetch log's `robots_unread` field was added with this correction. Its `robots_at`, `robots_hosts`, `robots_allows` and `addresses` fields, its example and check CK-45 were corrected with it.

Step 3 was corrected a third time on 2026-11-23, after step E3. Until then the command also stopped when a host's server answered that it has no robots file. The owner decided on 2026-11-23 to change that one case, and fixed no wording. Now the fetch goes on when a host's server answers the request for its robots file with status 404 or 410. That host has no robots file, so no rule of that host forbids the fetch. The line in the fetch log names the host under `robots_absent`, and not under `robots_unread`. The fetch still stops in every other case that stopped it before. Among them are: any other status from 400 to 499, such as 401, 403 and 429; any status from 500 to 599; a redirect; an answer with no content; no answer; text that is not UTF-8; and a file larger than the command reads. In each of those cases the robots file cannot be read, and the line names the host under `robots_unread`. This is narrower than RFC 9309, as the paragraph above gives it. The RFC lets a crawler go on for every status from 400 to 499, and the command goes on for two of them. So the command is still stricter than the RFC for the other statuses from 400 to 499, and it is no longer stricter for 404 and 410. No page was opened for this correction. An AI builder session (Claude) drafted it from the orchestrator session's account of the owner's decision, and it reaches the main branch only by a merge that the owner approves. The fetch log's `robots_absent` field was added with this correction. Its `robots_at`, `robots_unread` and `robots_allows` fields, its example and check CK-45 were corrected with it. How a robots file that was read is understood did not change.

It follows no link. The words "and does not try again the same day" were taken out of that sentence on 2026-11-23, after step E5. A run still fetches each address once, as step 4 says. The user agent it sends says plainly that it is this study's fetch command, and gives the contact the owner chooses. It never passes itself off as a browser. The user agent is set in `data/record.toml` as `fetch_agent`.

The command uses three standard-library modules, each documented on a page opened on 2026-11-22: [`urllib.request`](https://docs.python.org/3/library/urllib.request.html) opens an address, [`urllib.robotparser`](https://docs.python.org/3/library/urllib.robotparser.html) gives one of two readings of whether a user agent may fetch an address under the site's robots file, and [`csv`](https://docs.python.org/3/library/csv.html) reads tabular data in CSV format. The robots file is the one that [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.txt), opened on 2026-11-22, describes; that RFC says the rules are in a file named `/robots.txt` in the top-level path of the service, which is why there is one robots file for each host. It also says its rules are not a form of access authorization, which is why the terms are read as well.

How a robots file that was read is understood was corrected on 2026-11-23, after step E4. Until then the library's parser alone decided whether such a file allowed the fetch, and the paragraph above said that it answers that question. That parser does not read every robots file as RFC 9309 means it. It takes the first rule that matches, and not the longest. It reads `*` and `$` as plain text. It keeps only the first group for `*`, and it ends a group at a blank line. So it could allow a fetch that the file forbids. Now the command reads each robots file that was read a second time, by the RFC's own rules, and fetches an address only when both readings allow it. Two readings that must agree can only stop the fetch more often. The second reading follows the RFC's sections on groups and their user-agent lines (2.1, 2.2 and 2.2.1), on allow and disallow lines (2.2.2) and on special characters (2.2.3). It combines every group that names the command's product token, or else every group for `*`. The longest rule that matches wins, and an allow rule wins a tie. A `*` stands for any run of characters, and a `$` at the end of a pattern ends the match. The address and the pattern are compared percent-encoded. The command's product token is the start of its user agent, up to the first character that is not a letter, a hyphen or an underscore. Where the RFC leaves a case open, the module `fleetrecord/robots.py` says how it reads it. [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.txt), opened on 2026-11-23 a third time for this correction, was read in full by an AI builder session. An AI builder session (Claude) drafted the correction from the orchestrator session's account of the owner's decision. It reaches the main branch only by a merge that the owner approves. What a server's answer to the request for a robots file means did not change.

Where and when the fetch runs was open question 20. The owner decided it on 2026-11-23: the fetch runs on the owner's own machine, started by the owner or by a builder session whose step says to, once before each two-weekly update. A builder session runs it only when its step says to.

**The copy is not kept.** The command counts from the copy it fetched and then discards the copy. It keeps the copy's size and its SHA-256, so that anyone who fetches the same file can tell whether they hold the same bytes. Whether dated copies may be kept and republished was open question 19. The owner decided on 2026-11-23 that only counts are kept and republished. On 2026-12-04 the owner decided that, beside the counts, the fields of a register's records that "Timeline point 4" lists are kept and republished, from registers whose licence is open, with credit and a note of the change. The copy itself is still not kept. Those sentences are a correction of 2026-12-04, for the timeline. Step T5 built the keeping of those fields on 2026-12-07, under "Files of copied fields" below. The fetch keeps them only for a register whose file gives a `copied` table, and no register's file under `data/` gives one yet. No page and no download shows them yet. Until 2026-12-07 this paragraph said "Step T5 builds that. Until then only counts are kept."

**Count files.** `data/counts/<register>/<date>.toml`, one for each fetch, written by the command and never by hand. A second fetch of the same register on the same day writes `<date>-2.toml`, a third `<date>-3.toml`, and so on: the date, a hyphen, and the fetch's number on that day, from 2, with no leading zero. So no count file is written over, and the first fetch of a day keeps the name it always had. The two sentences before this one were added on 2026-11-23, after step E5. Until then step 2 refused a second fetch on one day, so no day had two count files.

| Field | Meaning |
| --- | --- |
| `register` | The register's key. A count file belongs to one register |
| `fetched` | The date of the fetch |
| `bucket` | The period each count covers. It is `month`: the calendar month, by the date the register itself gives each item. Open question 18 was decided so on 2026-11-23 |
| `complete_through` | The last period that had ended when the fetch was made. A later period is still open, and is not charted |
| `copy_bytes`, `copy_sha256` | The size and the SHA-256 of the copy that was counted |
| `series` | For each series key, the periods and the number of items the register lists in each |

A count is a whole number. It is that register's count for that period, as the register stood on the day of the fetch, and every page that shows it says so. A period in which the register lists nothing is written as 0. A register may revise its list, so a later count file may give a different number for the same period. Every count file is kept, and a chart is drawn from the latest one. The latest is the one whose name has the latest date, and among those of one day, the highest number. A name with no number is the first of its day. Those two sentences were added on 2026-11-23, after step E5.

Counts from different registers are never added, averaged, subtracted or merged: not in a data file, not by the build, and not in the words of a page. This is the rule the format already has for figures in entries.

**A wrong count.** A count file is never edited. If the command counted wrongly, the command is fixed and the register is fetched again on a later day. A line in the change log then says what was wrong, with `item` written `register/<key>`. Such a line has no content hash and no statuses, because a register's file is not an entry. This is the one way the chart parts reach the change log.

**The fetch log.** `data/fetches.toml`, one line for each fetch, appended by the command.

| Field | Meaning |
| --- | --- |
| `n` | A running number from 1 |
| `register` | The register's key |
| `at` | The date and time of the fetch, in UTC |
| `robots_at` | The date and time the last of the robots files was read, or was found to be one that cannot be read, or its host was found to have none. The words on a host that has none were added on 2026-11-23, after step E3 |
| `robots_hosts` | The hosts whose robots file the command asked for: the host of each address in the register's `data_urls`, each host once |
| `robots_unread` | The hosts among them whose robots file could not be read. Empty when each was read. Added on 2026-11-22, after step E2. A host that has no robots file is not named here. It is named under `robots_absent`. Those two sentences were added on 2026-11-23, after step E3 |
| `robots_absent` | The hosts among them that have no robots file: the server of each answered the request for that file with status 404 or 410. Empty when no host answered so. No host is named both here and under `robots_unread`. Added on 2026-11-23, after step E3 |
| `robots_allows` | `true` if each of those hosts either has no robots file, or has one that was read and allowed the fetch of the addresses on its host. When it is `false` the command stops, fetches no address, and still writes the line. The words on a host that has no robots file were added on 2026-11-23, after step E3 |
| `addresses` | The addresses fetched, each one of the register's `data_urls`. Empty when a robots file did not allow the fetch, or could not be read |
| `copy_bytes`, `copy_sha256` | As in the count file. Absent when nothing was fetched |
| `counts_file` | The count file the fetch wrote, as a path under `data/`. Absent when nothing was fetched |
| `counts_sha256` | The content hash of that count file, computed as for an entry, so that a count file made or changed by hand is refused |

An invented count file, and the fetch log that goes with it:

```toml
# Invented example. The counts and the copy's hash are made up.
register = "example-incidents"
fetched = 2031-05-02
bucket = "month"
complete_through = "2031-04"
copy_bytes = 48213
copy_sha256 = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"

[series.all]
"2031-01" = 14
"2031-02" = 9
"2031-03" = 17
"2031-04" = 12
"2031-05" = 1

[series.ai-agent]
"2031-01" = 0
"2031-02" = 2
"2031-03" = 1
"2031-04" = 3
"2031-05" = 0
```

```toml
# Invented example. The addresses and the copies' hashes are made up. Each count file's hash is the real content hash of its example.
[[fetch]]
n = 1
register = "example-incidents"
at = 2031-05-02T06:10:00Z
robots_at = 2031-05-02T06:09:58Z
robots_hosts = ["register.example"]
robots_unread = []
robots_absent = []
robots_allows = true
addresses = ["https://register.example/data/incidents.csv"]
copy_bytes = 48213
copy_sha256 = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
counts_file = "counts/example-incidents/2031-05-02.toml"
counts_sha256 = "2f10cb5fb496cf6a2803e790df45cab3944408ecccbd166118b40b56d21f5677"

[[fetch]]
n = 2
register = "example-observatory"
at = 2031-05-03T06:10:00Z
robots_at = 2031-05-03T06:09:59Z
robots_hosts = ["data.observatory.example"]
robots_unread = []
robots_absent = []
robots_allows = true
addresses = ["https://data.observatory.example/list.json"]
copy_bytes = 9120
copy_sha256 = "fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210"
counts_file = "counts/example-observatory/2031-05-03.toml"
counts_sha256 = "a3cec8d73d779f5ee9529b5652d43157328c53438a80d5fc7fb7f5629b9546a7"

[[fetch]]
n = 3
register = "example-incidents"
at = 2031-05-16T06:10:00Z
robots_at = 2031-05-16T06:09:57Z
robots_hosts = ["register.example"]
robots_unread = []
robots_absent = []
robots_allows = false
addresses = []

[[fetch]]
n = 4
register = "example-observatory"
at = 2031-05-17T06:10:00Z
robots_at = 2031-05-17T06:09:58Z
robots_hosts = ["data.observatory.example"]
robots_unread = ["data.observatory.example"]
robots_absent = []
robots_allows = false
addresses = []

[[fetch]]
n = 5
register = "example-observatory"
at = 2031-05-31T06:10:00Z
robots_at = 2031-05-31T06:09:58Z
robots_hosts = ["data.observatory.example"]
robots_unread = []
robots_absent = ["data.observatory.example"]
robots_allows = true
addresses = ["https://data.observatory.example/list.json"]
copy_bytes = 9344
copy_sha256 = "13579bdf02468ace13579bdf02468ace13579bdf02468ace13579bdf02468ace"
counts_file = "counts/example-observatory/2031-05-31.toml"
counts_sha256 = "30c6723a505ee5a0a74116968c4efba737c92d6f426e48800a8cf18be3e2a0d6"
```

The second line is the fetch of a second invented register, which is shown under "Charts and the page where the registers disagree". That register keeps its data on another host than its page, so the robots file read is that host's. The third line shows a fetch that stopped: the robots file no longer allowed it, so no address was fetched and no count file was written. The fourth line shows a fetch that stopped because the robots file could not be read. It was added on 2026-11-22, after step E2.

The fifth line shows a fetch that went on although no robots file was read. It is a fetch of the same register as the fourth line, on the same host, two weeks later. This time the host's server answered that it has no robots file. So the line names the host under `robots_absent`, says `robots_allows = true`, and names the address it fetched. The count file it names is shown with that register, under "Charts and the page where the registers disagree". The fifth line, and the `robots_absent` field in every line, were added on 2026-11-23, after step E3. Until then the paragraph above called the fourth line the last line.

**Files of copied fields.** *Step T5's reading of 2026-12-07. The orchestrator session chose the design that day. The owner decides on it at the merge of step T5.* `data/counts/<register>/<name>.copied.toml`, beside the count file `<name>.toml`. The fetch command writes it from the same copy as that count file, and never by hand. It writes one only for a register whose file gives a `copied` table. It writes the count file and this file together, or neither. A register without the table is fetched as before step T5, byte for byte.

| Field | Meaning |
| --- | --- |
| `register` | The register's key, as in the count file |
| `fetched` | The date of the fetch. The file's name is the count file's name, with `.copied.toml` in place of `.toml` |
| `copy_bytes`, `copy_sha256` | As in the count file |
| `credit` | The register's `credit`, word for word, as its file gave it on the day of the fetch |
| `change_note` | The note of the change that TQ-3 asks for, in fixed words: "Copied by this study from the register's data. Only the fields named here are kept from each record." |
| `copied` | The register's `copied` table, as its file gave it on the day of the fetch |
| `record` | One table for each item of the copy, in the copy's order, with the columns that `copied` names and no other |

Rules for the file:

- **Only the fields named.** A record holds only the columns that `copied` names. TL-08 refuses any other field. A title or a summary is never copied.
- **As the register gives it.** A value is kept as the copy gives it: a string, or, in a JSON copy, a list of strings. A value that is `null`, or a column that an item lacks, is left out of its record. Any other value stops the fetch, and nothing is written but the line of the fetch log.
- **Checked before it is written.** The fetch checks the file before it writes it. If the validator would refuse the file, the fetch writes neither file. So a record that holds an IP address or a credential-shaped string stops the fetch.
- **Addresses.** The columns that `copied` names under `sources` are the file's address fields. CK-11 refuses an address in any other column.
- **Its name.** CK-27 holds the file's name to its `fetched`, and its folder to its `register`.
- **Not in the fetch log.** The fetch log records the count file's hash, and not this file's. No check ties this file to a line of the log. Step T5's report asks the owner whether one should.

The spec does not say where the credit and the note of the change go. Step T5 puts them in this file, so that they travel with the fields. That is step T5's reading. So are the names `change_note`, `copied` and `record`, and the words of the note. The field is not called `change`, because the change log's lines are.

An invented file of copied fields, beside the invented count file under "Count files" above. Only two of its records are shown. The invented register above has no `copied` table. This file shows what the fetch writes for one that has this one.

```toml
# Invented example. The records, their dates and their addresses are made up.
register = "example-incidents"
fetched = 2031-05-02
copy_bytes = 48213
copy_sha256 = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
credit = "Contains data from the Example Incident Register, Example Institute, under the Example Open Data Licence 1.0."
change_note = "Copied by this study from the register's data. Only the fields named here are kept from each record."

[copied]
identifier = "id"
dates = ["reported"]
kind = "kind"
sources = ["links"]
ai = "tags"

[[record]]
id = "EX-0001"
reported = "2031-04-03"
kind = "intrusion"
links = "https://news.example/2031/04/report-one"
tags = "AI agent"

[[record]]
id = "EX-0002"
reported = "2031-04-17"
kind = "outage"
links = ""
tags = "other"
```

### Charts and the page where the registers disagree

*New on 2026-11-22. Approved by the owner the same day.*

**Chart files.** `data/charts/<key>.toml`, one for each chart. A chart draws on one register.

| Field | Meaning |
| --- | --- |
| `key` | A short name for the chart, used in its page's address |
| `kind` | `chart` |
| `form` | `line` or `bars`. Both are flat: time runs across and the count runs up |
| `title` | What the chart shows, in words that name the register and name no operator |
| `register` | The one register the chart draws on |
| `series` | The series of that register to draw. One or more |
| `note` | Anything a reader needs to read the chart rightly, such as a change in how the register counts. Optional |

What the build makes of a chart file:

- **A still image.** One SVG file, composed by the build itself. It holds no script, no animation, no link and no reference to anything outside the file. Since 2026-12-01, for the design step, the build draws each chart as four such images: wide and small, each in a light look and a dark one. Each has the same marks and the same text, and is complete on its own. The small one is drawn for a phone's width, with larger text for its size. The dark one has its own surface, inks and series colours, chosen for a dark surface. A page shows the small one on a narrow screen, and the dark one when the reader's system asks for a dark scheme. The email attaches the wide image in the light look.
- **The credit travels with it.** The image carries, as plain text inside it, the register's name, its address and the date of the data. Its page carries the register's full credit and a link. As step E6 built it, the image carries the register's credit as well. So it meets both this line and S-09, which asks an image for the credit. Those two sentences were added on 2026-11-24, after step E6. Since 2026-11-29, for the quiet launch, the image carries the line "Counted by month by this study from the register's data." after the credit, and its page carries it beside the credit.
- **A table of the same numbers** on the chart's page, one row for each period and one column for each series, with the register's own definition of each series above it.
- **Only complete periods.** A period still open when the data was fetched is left out of the image and marked in the table.
- **The count axis starts at zero.**
- **The same bytes every time.** The build writes the image's parts in a fixed order, with numbers in a fixed form, and puts no date or time of its own into it.

A chart names no operator, no model and no model's maker: not in its title, its note, its series labels or its image.

**Comparison files.** `data/comparisons/<key>.toml`, one for each set of series that count the same kind of thing in different registers.

| Field | Meaning |
| --- | --- |
| `key` | A short name for the comparison |
| `kind` | `comparison` |
| `title` | What is set side by side, in words that name no operator |
| `note` | How the registers differ in what they count, each in its own terms. Required, because two registers rarely count the same thing |
| `series` | Two or more items, each a `register` and one `series` of it. No two from one register |

**The page where the registers disagree.** The build makes it from the comparison files and the latest count file of each register. For each comparison it shows:

- the title and the note;
- each register's name, credit, link and data date, and its own definition of its series;
- one table: a row for each period that is complete in every count file compared, and a column for each register;
- in each row where the counts are not all equal, the words "the registers differ";
- each register's own chart of that series, one beside the other.

It shows both counts and says where they differ. It computes nothing from them: no sum, no average, no difference, no ratio and no ranking. Why two registers differ is not for the study to say, beyond what the note quotes from each register's own definition.

A second invented register and its counts, so that the comparison below has two:

```toml
# Invented example. A second made-up register. It publishes no terms of use, and its data is on another host than its page.
key = "example-observatory"
kind = "register"
name = "Example Observatory List"
publisher = "Example Observatory"
url = "https://observatory.example/"
records = "Incidents that the Example Observatory's staff confirm, one entry for each."
use = "data"
licence = "Example Attribution Licence 2.0"
licence_url = "https://observatory.example/licence"
open_licence = true
terms_url = "none"
credit = "Source: Example Observatory List, Example Observatory, Example Attribution Licence 2.0."
fetch_allowed = true
data_urls = ["https://data.observatory.example/list.json"]
format = "json"

[[readings]]
key = "rd1"
of = "licence"
by = "ai-compiler"
on = 2031-04-21
how = "full_text"
covered = "the whole licence text"

[[series]]
key = "agent-led"
label = "Agent-led incidents"
definition = "Incidents in which the Observatory's staff judge that an AI agent carried out the main steps."
date_field = "confirmed_on"
where = [{ field = "category", equals = "agent-led" }]
```

```toml
# Invented example. The counts and the copy's hash are made up.
register = "example-observatory"
fetched = 2031-05-03
bucket = "month"
complete_through = "2031-04"
copy_bytes = 9120
copy_sha256 = "fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210"

[series.agent-led]
"2031-01" = 1
"2031-02" = 2
"2031-03" = 4
"2031-04" = 3
"2031-05" = 0
```

A later count file of the same register. It is the one that the fifth line of the invented fetch log names. Its counts for the months that were complete are the same as in the first, so the table below does not change. It was added on 2026-11-23, after step E3, with that line:

```toml
# Invented example. The counts and the copy's hash are made up.
register = "example-observatory"
fetched = 2031-05-31
bucket = "month"
complete_through = "2031-04"
copy_bytes = 9344
copy_sha256 = "13579bdf02468ace13579bdf02468ace13579bdf02468ace13579bdf02468ace"

[series.agent-led]
"2031-01" = 1
"2031-02" = 2
"2031-03" = 4
"2031-04" = 3
"2031-05" = 2
```

An invented chart and an invented comparison:

```toml
# Invented example.
key = "example-incidents-by-month"
kind = "chart"
form = "line"
title = "Incidents listed by the Example Incident Register, by month"
register = "example-incidents"
series = ["all", "ai-agent"]
```

```toml
# Invented example.
key = "incidents-tied-to-ai-agents"
kind = "comparison"
title = "Incidents that two registers tie to AI agents, by month"
note = "The two registers do not count the same thing. The Example Incident Register counts incidents that its editors tagged. The Example Observatory List counts incidents that its staff confirmed as led by an agent."

[[series]]
register = "example-incidents"
series = "ai-agent"

[[series]]
register = "example-observatory"
series = "agent-led"
```

What the page would show for that comparison, from the latest invented count file of each register. May 2031 is left out, because it was still open when each register was fetched. The first of those sentences was reworded on 2026-11-23, after step E3, when the second register got a later count file. Until then it said "from the two invented count files".

| Period | Example Incident Register: incidents tagged AI agent | Example Observatory List: agent-led incidents | |
| --- | --- | --- | --- |
| 2031-01 | 0 | 1 | the registers differ |
| 2031-02 | 2 | 2 | |
| 2031-03 | 1 | 4 | the registers differ |
| 2031-04 | 3 | 3 | |

### The email

*New on 2026-11-22. Approved by the owner the same day.*

The study sends one email every two weeks, with one chart. Each email belongs to an update, and `data/updates.toml` has one line for each update.

| Field | Meaning |
| --- | --- |
| `n` | A running number from 1 |
| `date` | The date of the update |
| `chart` | The key of the one chart the email carries |
| `sent` | The date the owner sent the email. Absent until then |

`python -m fleetrecord email <n> --out <folder>` writes the email for update `n` into a folder outside the repository. It sends nothing. Sending is the owner's act, through the service chosen under open question 13.

The email holds, in this order: the study's name; its opening line; the chart's title; the chart, with the chart's note before it where the chart's file gives one; a plain table of the same numbers; a line that names the register and its publisher; the register's note, where its file gives one; the register's credit; the line that this study counted the register's data by month; the sentence that the counts stay under the register's own licence; the register's address; the date of the data; the standing lines that the study is not real-time, that it is not security advice, and that AI agents help compile it and the owner reviews every entry; the addresses of the chart's page and of the corrections page; and how to stop receiving it. Its fixed words come from `pages/email.toml`.

That list was corrected on 2026-11-26, after step E7. Step E7 built the opening line, the line that names the register and its publisher, the register's note and the sentence on the counts' licence. Until the correction the list did not name them. The correction added the chart's note and the line that AI agents help compile the study, and built both. As step E7 built it, the email's subject is the study's name and the chart's title. The site had no address then, so the email gave each page's address as its path on the site. Since 2026-11-28, for step E8, the record file gives the site's address as `site_url`, and the email gives each page's full address under it. A link in a fixed word is written as its words and then its address in brackets, because the email is plain text. The line that this study counted the register's data by month was added to that list on 2026-11-29, for the quiet launch. Its words are "Counted by month by this study from the register's data."

It holds nothing else. There is one chart and no second one. There is no text from any entry and no name of an operator, a model or a model's maker. As "The site" says of every page, it carries no offer, price, advertisement or sales element of any kind.

In what form the chart goes into the email was open question 22. The owner decided it on 2026-11-25: the SVG image as an attachment, the same numbers as a table in the text, and a link to the chart's page.

An invented update:

```toml
# Invented example.
[[update]]
n = 1
date = 2031-05-05
chart = "example-incidents-by-month"
sent = 2031-05-05
```

### Attack entries

*New on 2026-11-22. Approved by the owner the same day.*

An attack entry covers one claimed AI-agent attack: a published claim that AI agents carried out an attack on a system or a service. It gets one page, which says what the source claims, what its evidence shows, what was affected and the published fix, with a status.

An attack entry is an entry. Its ID is `X-nnn` and its file is `data/attacks/X-nnn.toml`. The letter stands for nothing; it keeps the series apart from the other three. Every rule under "Entries and IDs" holds for it.

It has the format of a fleet record, with `kind = "attack"`. Everything this spec says of entries holds for it: the claims and what their evidence shows, the sources and their readings, the statuses and the headline rule, the attribution rules, the `publication` table, the change log, and all three gates before publication. It adds three fields:

| Field | Meaning |
| --- | --- |
| `affected` | What was affected: one item for each system, product or service that a source says was affected. Required, and not empty |
| `fix_state` | `published`, `none_found` or `not_applicable`. Required, so that a missing fix is never read as no fix |
| `fixes` | The published fixes. Required. Not empty when `fix_state` is `published`, and empty otherwise |

`affected` items: `what` (the system, product or service, as the source names it); optional `party` (who makes or runs it); `effect` (what the source says happened to it, in a sentence); `sources`; and `rests_on`.

`fixes` items: `by` (the party that published the fix, which is the vendor or the maintainer); `advisory` (the key of a source of kind `vendor_advisory`); optional `date`; `says` (what the advisory says was changed, in a sentence); and `rests_on`.

Rules for attack entries:

- **The published fix is the vendor's own.** "The published fix" means the vendor's or the maintainer's own advisory, linked. A fix that only someone else reports is a claim and goes under `claims`; `fix_state` is then `none_found`.
- **No fix found is said.** `none_found` means that no advisory was found by the date the entry was last checked, and the page says so in those words. `not_applicable` means the sources describe nothing that a vendor could fix.
- **No exploit detail.** Nothing under `affected` or `fixes` says how the attack worked. It says which system and which fix, and no more. Publishing rule 4 holds.
- **Named with a basis.** Who carried out the attack is named only under `attributions`, with its basis, as in every entry. A vendor is a party with the role `vendor`, and is named as the maker or maintainer of what was affected.
- **Read in a page's own words.** Before an attack entry is `publishable`, each fix rests on a reading of the advisory's own words, and each `affected` item on a reading of a page's own words.
- **Which attacks.** The owner chooses which claimed attacks the study examines (open question 25). As this spec stands, an attack directed by a person is out of scope, under the decision in open question 5. So no attack entry is written for one until the owner answers question 25.

An invented attack entry:

```toml
# Invented example. Every party, source, product and event here is made up.
id = "X-000"
kind = "attack"
name = "Claimed agent attack on the Example Mail sign-in"
summary = "The Example Research Group reports that an AI agent, working without a person directing each step, got into test accounts of the Example Mail service. Example Mail has published an advisory that confirms a weakness in its sign-in and says it is fixed. The advisory does not say what carried out the attack."
found_by = ["the finders' own test accounts"]
status = "reported"
status_note = "The weakness and its fix are confirmed by the vendor. That an AI agent carried out the attack is reported and not confirmed."
fix_state = "published"
attributions = []
infrastructure = []
scale = []
links = []
caveats = []
unverified = []

[[observed]]
text = "12 to 14 June 2031"
from = 2031-06-12
to = 2031-06-14
sources = ["s1"]

[[venues]]
description = "A hosted mail service"
party = "p-mail"

[[parties]]
key = "p-mail"
name = "Example Mail"
kind = "organisation"
roles = ["venue", "vendor"]

[[parties]]
key = "p-group"
name = "The Example Research Group"
kind = "organisation"
roles = ["finder"]

[[sources]]
key = "s1"
publisher = "The Example Research Group"
title = "An agent in the test accounts"
url = "https://group.example/reports/agent-in-test-accounts"
published = 2031-06-20
kind = "first_report"

[[sources.readings]]
key = "rd1"
by = "ai-compiler"
on = 2031-06-25
how = "extracts"
covered = "the passages on the dates, on what was entered and on why the group says an agent did it"

[[sources]]
key = "s2"
publisher = "Example Mail"
title = "Security advisory: sign-in"
url = "https://mail.example/security/advisories/sign-in"
published = 2031-06-18
kind = "vendor_advisory"

[[sources.readings]]
key = "rd2"
by = "ai-compiler"
on = 2031-06-25
how = "full_text"
covered = "the whole advisory"

[[claims]]
key = "c1"
core = true
claim = "The Example Research Group says its test accounts on Example Mail were entered through a weakness in the sign-in."
sources = ["s1"]
shows = "The report gives the dates and the accounts entered, which were the group's own. Example Mail's advisory confirms a weakness in the sign-in over the same dates."
rests_on = ["rd1", "rd2"]
status = "confirmed"
confirmed_by = ["r1"]

[[claims]]
key = "c2"
core = true
claim = "The group says an AI agent carried out the attack, with no person directing each step."
sources = ["s1"]
shows = "The report describes the agent's own record of its steps. It does not publish that record, so a reader cannot inspect it."
rests_on = ["rd1"]
status = "reported"

[[responses]]
key = "r1"
party = "p-mail"
kind = "statement"
date = 2031-06-18
says = "Example Mail's advisory confirms a weakness in its sign-in and says it was fixed. It does not say what carried out the attack."
read = "first_hand"
sources = ["s2"]
rests_on = ["rd2"]

[[affected]]
what = "The sign-in of the Example Mail service"
party = "p-mail"
effect = "The report says test accounts were entered. The advisory says no customer account was."
sources = ["s1", "s2"]
rests_on = ["rd1", "rd2"]

[[fixes]]
by = "p-mail"
advisory = "s2"
date = 2031-06-18
says = "The advisory says the sign-in was changed on Example Mail's own servers, and that customers need do nothing."
rests_on = ["rd2"]

[publication]
state = "draft"
last_checked = 2031-06-25
last_checked_by = "ai-compiler"

[[publication.replies]]
party = "p-mail"
state = "not_sent"

[[publication.replies]]
party = "p-group"
state = "not_sent"
```

What the example shows. The fix is the vendor's own advisory, read in full, and nothing about the fix comes from anyone else. The entry has two core claims with different statuses, so its headline is the weaker one and `status_note` says which part has which. No operator is named, because no source names one.

## Fixed constraints and approval gates

### The publishing rules as checks

The owner fixed eight publishing rules for the record. They are given here in substance.

1. **Claims and evidence apart.** Report what a source claims and what it shows as two separate things. Where the evidence is hosting only, say so.
2. **Infrastructure, not operators.** Name infrastructure. Name an operator only when the operator has confirmed, or in the finders' own hedged words with the hedge kept.
3. **No individuals, no addresses.** No individuals' names beyond published authors. No raw IP addresses.
4. **Nothing that helps.** No lure text, no exploit detail, no credentials, nothing that would help an agent or a person avoid being noticed.
5. **Nothing of the owner's own making.** No lures or decoys of the owner's own. The record is built from what others publish and what public logs show.
6. **Not real-time.** No claim to be real-time. Every record carries the date it was last checked.
7. **Corrections in public.** Corrections are logged publicly with their date. A legal notice about an entry means that entry comes down and publication pauses until a lawyer has reviewed it.
8. **AI help, stated.** The pages say that AI agents help compile the record and that the owner reviews every entry. The first drafts were compiled with Claude, an AI model. The company that makes Claude appears in the record; its entries are treated like any other, and the public pages name it and say so.

On 2026-11-22 the owner added six rules for the study, to stand beside the eight. They are given here in substance, and are new in this revision.

9. **Charts name no operator.** A chart of counts names no operator. An event on the timeline is not a chart. It names an operator only as rule 2 allows. Those two sentences are a correction of 2026-12-04, for the timeline.
10. **Disagreement is shown.** Where two registers disagree, the page shows both and says so.
11. **Registers are credited.** Every source register is credited by name with a link, under its own licence. A register with no open licence is linked and not copied.
12. **Fetching is limited.** Each source's robots file and terms are followed. A register that asks to be left out is left out. Until 2026-11-23, after step E5, this rule also said that each source is fetched no more than once a day. The owner removed that limit.
13. **The published fix is the vendor's own.** "The published fix" means the vendor's or maintainer's own advisory, linked. No exploit detail, as in rule 4.
14. **Flat charts only.** A 3D view is not part of the study.

Each rule has at least one named check. A check is **mechanical** when the validator can refuse the file, and **review-only** when it rests on the owner's read. The label is meant honestly: a mechanical check catches a shape, and a review-only check is the only thing that catches a meaning. A check whose kind is **withdrawn** is no longer made, and needs no planted bad example. It keeps its ID and its row, so that other sections can still refer to it. That sentence was added on 2026-11-23, after step E5, when CK-44 was withdrawn. Every mechanical check needs at least one planted bad example, made in the step that builds the check: a small invented set of files under `tests/planted/` that breaks that check and no other. The last column names that step. The rule column gives the publishing rule a check serves; `gates` marks the steps before publication, and `format` marks checks of the record format itself.

| Check | Name | Rule | Kind | What it refuses, or what the owner confirms | Planted bad example |
| --- | --- | --- | --- | --- | --- |
| CK-01 | claim-evidence-apart | 1 | mechanical | A claim without a `claim` text, a `shows` text or a source | Required in E9 |
| CK-02 | hosting-only-said | 1 | mechanical | An attribution whose only evidence is `hosting` and whose `hosting_only` is not `true`; `hosting_only = true` beside evidence other than `hosting` and `naming_artefact`; an operator named on a hosting-only attribution | Required in E9 |
| CK-03 | source-opened-state | 1 | mechanical | A source with no opened-or-not state: neither a reading nor a `not_opened` value, or both; a reading without a reader, a date, a kind or what it covered; a reader the record file does not list; a reading dated in the future | Required in E9 |
| CK-04 | true-to-source | 1 | review-only | That each `claim` says what its source claims and no more, each `shows` says what the evidence shows and no more, and the summary reads as a report of sources | None: rests on the owner's read |
| CK-05 | operator-basis | 2 | mechanical | An operator, a model or a model's maker named without a basis: an attribution with `named = true` and no basis, or without the confirming response or the quote its basis requires; a party with the role `operator` or `model_maker` and no attribution; the name of such a party, or of a model, anywhere in an entry that has no based attribution for it. Source addresses are exempt; source titles are not | Required in E9 |
| CK-06 | hedge-kept | 2 | review-only | That each `quote` is the finders' exact words with the hedge in it, that the record's own wording adds no certainty, and that infrastructure is named as the source names it | None: rests on the owner's read |
| CK-07 | ip-address | 3 | mechanical | An IPv4 or IPv6 address in any field, including one inside a source's address, one followed by a port or a prefix length, and one disguised with brackets or with the word "dot". The validator errs towards refusing: a false alarm is fixed by rewording | Required in E2, one IPv4 and one IPv6 |
| CK-08 | person-is-author | 3 | mechanical | A party of kind `author` with no source they wrote; an email address in any entry or guide file | Required in E9 |
| CK-09 | no-other-individuals | 3 | review-only | That no individual is named or made identifiable anywhere else, and that an office-holder is referred to by office | None: rests on the owner's read |
| CK-10 | credential-shaped | 4 | mechanical | A credential-shaped string, as defined below | Required in E2 |
| CK-11 | address-only-in-sources | 4 | mechanical | A web address with a scheme, a path or a query in any field other than a source's `url` and, since 2026-11-22, the address fields of a register's file and of the fetch log; a percent-encoded sequence in any text field. Since 2026-11-22, after step E2, the address inside a link written `[words](address)` in a text of a file under `pages/` is not refused, and a link in any other file is. Since 2026-11-28, for step E8, the record file's `site_url` is an address field as well, and an address there is not refused | Required in E2 |
| CK-12 | no-working-detail | 4 | review-only | That no entry or guide page holds lure text, exploit detail, the steps of a method, or anything that would help an agent or a person avoid being noticed | None: rests on the owner's read |
| CK-13 | published-source | 5 | mechanical | A claim, attribution, figure, response, link, caveat or infrastructure item that cites no source in its entry; a source with no publisher, or with no public address when its kind is not `reply`; a method seen in no record; a guide section that covers no method | Required in E9 |
| CK-14 | no-own-lures | 5 | review-only | That the owner runs no lure, decoy or honeypot, and that nothing in the record comes from one of the owner's own | None: rests on the owner's read and conduct |
| CK-15 | last-checked | 6 | mechanical | A missing last-checked date, one that is not a date, or one in the future; a missing `last_checked_by` | Required in E9 |
| CK-16 | standing-lines | 6, 8 | mechanical | A `pages/notices.toml` that lacks any of its seven lines, or holds an empty one | Required in E7 |
| CK-17 | change-logged | 7 | mechanical | An entry in the change log, which includes every published entry, whose content has changed without a change-log line; a `publishable` entry with no line; a malformed log, as listed under "How the log is checked" | Required in E9 |
| CK-18 | correction-complete | 7 | mechanical | A `correction` line after its item's `published` line without a date, a summary, what the entry said and what it says now | Required in E9 |
| CK-19 | legal-notice-pause | 7 | mechanical | Any line other than `suspended`, `restored` or `withdrawn` while an entry is suspended; a suspension ended without `lawyer_reviewed`; a suspended or withdrawn entry whose file still holds content or has no dated notice | Required in E9 |
| CK-20 | log-append-only | 7 | review-only | That no earlier change-log line has been edited or removed | None: rests on the owner's read of the diff |
| CK-21 | about-says | 8 | mechanical | An about page without any one of its required sections, or whose `compiled-with` section does not contain the `system` and `maker` named in the record file | Required in E7 |
| CK-22 | owner-signoff | 8 | mechanical | An entry marked `publishable` without the owner's sign-off date, with a sign-off date in the future, or whose `signed_hash` is not its content hash | Required in E9 |
| CK-23 | owner-read | 8 | review-only | That the owner has read the entry against its sources before signing, and that the pages' words about AI help are true of how the entry was made | None: rests on the owner's read |
| CK-24 | reply-wait | gates | mechanical | An entry marked `publishable` that names a party with no `replies` item, with a notice not sent, or whose right-of-reply wait has not ended; a notice dated before the entry's `entered` line | Required in E9 |
| CK-25 | legal-view | gates | mechanical | An entry marked `publishable` with no `legal_view` date | Required in E9 |
| CK-26 | notice-again | gates | review-only | That a party is sent the entry again when a change after its notice alters what the entry says about it | None: rests on the owner's read |
| CK-27 | schema | format | mechanical | An unknown field, a missing required field, a value of the wrong type or outside its fixed list, a file whose name is not its ID, a duplicate key inside an entry; and, since 2026-11-23, after step E4, a register's `items_key` beside any `format` but `json`; and, since 2026-11-23, after step E5, a count file whose name is not its `fetched` date, alone or followed by a hyphen and a number from 2; and, since 2026-11-24, after step E6, an empty `note` in a register's file; and, as step E6 built it, an empty `title` or `note` in a chart's file and an empty `title` in a comparison's file, words added on 2026-11-26, after step E7 | Required in E2 |
| CK-28 | cross-reference | format | mechanical | A reference to an entry, method, guide section, reader or key that does not exist, anywhere: `links`, `seen_in`, `methods`, `records`, `confirmed_by`, `disputed_by`, `conflicts_with`, `attribution`, `known_through`, `sources`, `rests_on`, `party`, `about`, `by`, and `item` and `status_reading` in the change log; and, since 2026-11-22, `advisory`, `register`, `series` and `chart` | Required in E2 |
| CK-29 | id-stable | format | mechanical | A gap or a duplicate in a series of IDs; an ID in the change log with no file; a reserved example ID in `data/` | Required in E9 |
| CK-30 | status-basis | format | mechanical | A `confirmed` claim with no confirming response, or only an `unread` one; a `disputed` claim with no challenge named; a stored headline status that is not the computed one; core claims of mixed status with no `status_note`; an entry with no core claim | Required in E9 |
| CK-31 | status-change | format | mechanical | A change-log line that changes a status without naming a reading of the page's own words, dated on or before the line, that the changed claim or the response confirming or disputing it rests on | Required in E9 |
| CK-32 | guide-marks | format | mechanical | A sign whose `basis` is not `reported` or `inferred`; a method without `seen_in` or an evidence line; a method that belongs to no section | Required in E9 |
| CK-33 | first-hand-own-words | 1 | mechanical | `read = "first_hand"` on an item whose weakest reading is a summarising tool's account or none; `read = "unread"` on an item that rests on a reading; any other value on an item that rests on none | Required in E9 |
| CK-34 | own-words-before-publishable | gates | mechanical | An entry marked `publishable` in which a quote, a figure, an attribution that prints a name, a response that confirms or disputes a claim, or a core claim rests on no reading, or on any reading that is not of the page's own words | Required in E9 |
| CK-35 | reading-covers | gates | review-only | That each reading an item points to really covered what the item says, that each quote matches the page word for word, and that a page marked as a party's own is that party's | None: rests on the owner's read |
| CK-36 | no-old-wording | 7 | mechanical | Before an item's `published` line: a `correction` or an `update` line that holds `was` or `now`, that lacks `changed`, or whose summary is not exactly the one the command writes | Required in E9 |
| CK-37 | change-kind-true | 7 | review-only | That `changed` names the kind of thing that really changed, and that a correction after publication withholds old wording that must not be repeated | None: rests on the owner's read |
| CK-38 | legal-view-first | gates | mechanical | A right-of-reply notice recorded as sent while the entry has no `legal_view` date, or dated before that date | Required in E9 |
| CK-39 | register-written-down | 11 | mechanical | A register's file without its name, publisher, address, licence, licence address, terms address, credit or `use`; `use = "data"` where `open_licence` is not `true`; `use = "left_out"` with no date; and, as proposed on 2026-11-22, after step E2, `licence = "none stated"` beside `open_licence = true` or beside a licence address, and `licence_url = "none"` beside any other licence | Required in E2 |
| CK-40 | licence-read-first | 11, gates | mechanical | A register used for data without a `full_text` reading of its licence, or of its terms where it publishes terms, by a reader the record file lists; a fetch-log line dated before either reading | Required in E2 |
| CK-41 | licence-read-true | 11 | review-only | That the licence and the terms were read in full, that the file says what they say, that the licence is open, and that the credit is the one the licence asks for | None: rests on the owner's read |
| CK-42 | credit-with-data | 11 | mechanical | A count file or a fetch-log line that names no register, or one that does not exist; a register used for data with an empty credit | Required in E3 |
| CK-43 | no-data-from-unused | 11, 12 | mechanical | A count file for a register whose `use` is `linked_only` or `left_out`; a fetch-log line for such a register, dated on or after the day it was left out | Required in E3 |
| CK-44 | fetch-a-day-apart | 12 | withdrawn | Withdrawn 2026-11-23, after step E5: the owner removed the limit of one fetch of a register a day. The owner's words were first "we shouldnt have restrictions like one request a day, scan now". Asked "Keep the once-a-day limit on downloads?", the owner answered "Remove it". Until then the check refused two lines of the fetch log for one register less than 24 hours apart. Step E3 built it, and the correction after step E5 removed its code and its planted bad example | None: withdrawn |
| CK-45 | fetch-allowed | 12 | mechanical | A fetch-log line with no robots check; one whose robots check did not cover the host of every address in the register's `data_urls`; one that fetched an address although its robots check did not allow it; one for a register whose file does not say `fetch_allowed = true`; an address that is not one of the register's `data_urls`; and, since 2026-11-22, after step E2, one that names a host under `robots_unread` and does not say `robots_allows = false`, or names one there that is not among its `robots_hosts`; and, since 2026-11-23, after step E3, one that names a host under `robots_absent` that is not among its `robots_hosts`, or that it also names under `robots_unread`; and, since 2026-11-23, after step E4, one that says `robots_allows = false` although it names every host under `robots_absent` and none under `robots_unread`, one whose `robots_at` is after its `at`, and one whose `n` is not its place in the log, which numbers its lines 1, 2, 3 without a gap or a repeat | Required in E3 |
| CK-46 | terms-followed | 12 | review-only | That the terms, as read, allow what the fetch does; that a register that asked to be left out was left out at once; and that the user agent says truthfully what the command is | None: rests on the owner's read and conduct |
| CK-47 | counts-as-fetched | format | mechanical | A count file with no line in the fetch log; one whose content hash is not the hash its line records, which is a count file made or changed by hand; a count that is not a whole number; a count file that names more than one register | Required in E3 |
| CK-48 | only-fetch-touches-network | 12 | mechanical | A module of the package, other than the fetch command, that imports a module that opens network connections; a test run that opens one | Required in E3 |
| CK-49 | count-names-no-party | 9 | mechanical | The name of a party that has the role `operator` or `model_maker` in any entry, or of a model that any entry names, anywhere in a register's file, a count file, a chart, a comparison or an update. Until the first entries exist there is no such name to look for, and CK-50 carries the rule alone | Required in E9 |
| CK-50 | no-operator-on-charts | 9 | review-only | That no register's file, chart, comparison or email names or points to an operator, a model or a maker, whether or not an entry holds that name | None: rests on the owner's read |
| CK-51 | comparison-has-two | 10 | mechanical | A comparison with fewer than two series, with two series from one register, or with no note; one that draws on a register not used for data, or on a series that register does not define | Required in E6 |
| CK-52 | two-registers-in-use | 10 | mechanical | With `--release`: fewer than two registers used for data that have a count file, or no comparison at all | Required in E6 |
| CK-53 | chart-one-register | 10 | mechanical | A chart that draws on more than one register, on a register not used for data, or on a series that register does not define | Required in E6 |
| CK-54 | comparison-fair | 10 | review-only | That the series set side by side count things a reader may fairly compare, that the note says how they differ, and that no page's words add, average or rank the registers | None: rests on the owner's read |
| CK-55 | charts-flat | 14 | mechanical | A chart whose `form` is not `line` or `bars` | Required in E6 |
| CK-56 | one-chart-per-email | format | mechanical | An update with no chart, or with more than one; an update whose chart does not exist; updates numbered or dated out of order | Required in E7 |
| CK-57 | fix-is-advisory | 13 | mechanical | An attack entry with no `fix_state`, or with nothing under `affected`; `fix_state = "published"` with no fix, or any other state with one; a fix whose `advisory` is not a source of kind `vendor_advisory` with an address, or whose `by` is not a party with the role `vendor`; an `affected` item that cites no source | Required in E9 |
| CK-58 | advisory-is-own | 13 | review-only | That each advisory is the vendor's or the maintainer's own, and that nothing under `affected` or `fixes` is exploit detail | None: rests on the owner's read |
| CK-59 | first-source-read | gates | mechanical | A fleet record, an adjacent record or an attack entry with no source of kind `first_report`; one marked `publishable` in which a first report has no reading of its own words; an attack entry marked `publishable` in which a fix or an `affected` item rests on no reading, or on any reading that is not of a page's own words | Required in E9 |

Where two checks could refuse one fault, one of them owns it, so that one fault gives one refusal. As steps E6 and E7 built them, CK-56 owns an update's `chart` that has no file, and CK-28 does not refuse it. CK-53 owns a chart's `series` that its register does not define, and CK-51 owns a comparison's. CK-28 still refuses a series of a count file that its register does not define. For CK-56, an update is dated out of order when its date is earlier than the date of the update before it. Two updates on one day pass. This paragraph was added on 2026-11-26, after step E7.

A **credential-shaped string** is any of these: a line containing the words `PRIVATE KEY` between runs of hyphens; a word such as `password`, `secret`, `token`, `api key` or `authorization` followed by `=` or `:` and eight or more characters with no space, with or without one more word and a space before those characters; a web address with a user name and password before the host; an unbroken run of 32 or more letters, digits and the characters `+ / _ - =` that holds at least one letter and one digit; and any pattern a build step adds for a well-known issuer's key format, each taken from the issuer's own documentation with its address and the date it was opened. No step has added one yet: steps E2 and E3 opened no page. The run rule does not apply to a source's `url` or to the `hash` and `signed_hash` fields. Nor does it apply to the `copy_sha256`, `counts_sha256` and `counts_file` fields of a count file and of the fetch log, or to the address fields of a register's file and of the fetch log. The others apply everywhere. Since 2026-11-23, after step E4, the run rule does not apply either to the `robots_hosts`, `robots_unread` and `robots_absent` fields of the fetch log, because a host cannot be reworded. CK-07 still refuses an IP address there.

That definition was corrected in two places on 2026-11-22, after step E2. First, the words "with or without one more word and a space before those characters" were added. A scheme word before the value, as in an `Authorization` line that says `Bearer`, had hidden a value shorter than the 32 characters of the run rule. Second, the sentence that starts "Nor does it apply" was added. The run rule had refused the hashes and the count file's path that the fetch command itself writes. It could also refuse a real address, which nobody can reword. The address fields of a register's file are `url`, `licence_url`, `terms_url` and `data_urls`. The address field of the fetch log is `addresses`. The other three shapes are still refused in all of those fields. With the run rule lifted, this check no longer catches a key written into the path of an address. That rests on the owner's approval of each register's file.

Planted examples are invented throughout. A planted IP address comes from the blocks reserved for documentation: [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.txt) reserves three IPv4 blocks for use in documentation and [RFC 3849](https://www.rfc-editor.org/rfc/rfc3849.txt) reserves an IPv6 prefix for it (both opened on 2026-11-14). A planted web address uses the `.example` name that [RFC 2606](https://www.rfc-editor.org/rfc/rfc2606.txt), opened on 2026-11-14, recommends for documentation and examples. A planted credential is made up, was never a real one, and says `FAKE` wherever its pattern allows. `tests/fixtures/good/` holds a small invented record that passes every check; each planted example is a copy of it with one thing broken. An example names its check by its folder's name, which starts with the check's ID and a hyphen, as in `CK-07-ipv4`. That sentence was added on 2026-11-22, after step E2. As the tests hold it, the one thing broken is one field of one file, or, since step E6, one file added or one file removed. So the examples of CK-16 and CK-21 that step E7 made each change one section's `id`. Those two sentences were added on 2026-11-26, after step E7.

The validator prints one line per refusal with the check's ID, the file, the field and a message, and exits 0 only when there is none. Two of its checks depend on the date, CK-15 and CK-24; `--today` sets the date so tests do not depend on the clock.

### Before publication

Three things come before any entry is published, in this order. Each is the owner's act, and each leaves a state in the entry's `publication` table that the validator can read.

| Order | Gate | What the owner does | What the entry records | Check |
| --- | --- | --- | --- | --- |
| 1 | The owner's read and sign-off | Reads the entry against its sources and signs it | `owner_signoff`, `signed_hash` | CK-22, CK-23 |
| 2 | A lawyer's view | Gets a lawyer's view that covers the entry. Whether and how to send the notices is one of the questions put to the lawyer | `legal_view`, a date and nothing else | CK-25 |
| 3 | Right of reply | After the lawyer's view, sends each party the entry names a notice showing what the entry says, and waits 10 working days | For each party: `state`, `notice_sent`, `reply_received` | CK-24, CK-26, CK-38 |

The order is fixed. No notice is sent before the lawyer's view is in, and the validator refuses a notice dated before the entry's `legal_view` date or recorded with none. This spec has no state for a notice held back on a lawyer's advice. If that advice comes, the entry cannot be `publishable` as the spec stands, and the owner decides how the spec changes.

The wait. It ends at the end of the tenth working day after the day the notice was sent, and the entry can be `publishable` from the next day. Working days are Monday to Friday. The validator knows no public holidays, so what it enforces is a minimum and the owner may wait longer. For example, a notice sent on Friday 11 April 2031 gives a wait that ends with Friday 25 April 2031. A reply does not shorten the wait (open question 11).

Readings. Beside the three gates, an entry is `publishable` only if every quote, every figure, every attribution that prints a name, every response that confirms or disputes a claim, and every core claim points to a reading of the page's own words that covers it. That the pointer exists and that every reading it names is a `full_text` or an `extracts` reading is mechanical (CK-34). That the reading really covered the item rests on the owner's read (CK-35). None of this is asked of a `draft`.

First source. This paragraph is new on 2026-11-22, and the owner approved it the same day. Every record of the study's own is read at its first source before it is published. The records of the study's own are the fleet records, the adjacent records and the attack entries. Each has at least one source of kind `first_report`, and it is `publishable` only if every such source has a reading of its own words. That the reading exists is mechanical (CK-59). That it covered the record rests on the owner's read (CK-35). Who must make that reading, and whether it must be of the whole text, is open question 26. A count taken from a register is not a record of the study's own, and is stated as that register's count.

An entry is `publishable` only when all three gates are met, its readings are as above, and it has a line in the change log. Setting that state is the owner's act.

### Before the chart parts are published

*New on 2026-11-22. Approved by the owner the same day.*

The chart parts are the registers, the counts, the charts and the page where the registers disagree. Four things come before any of them is published.

| Order | What comes first | What records it | Check |
| --- | --- | --- | --- |
| 1 | Each register's licence and terms are read in full and written down, before its data is used | The register's file: its `readings`, its licence fields and its credit | CK-40, CK-41 |
| 2 | The owner approves each register's file, count file, chart file and comparison file, as a change under `data/` | The merge that the owner approves | The approval gate |
| 3 | Every count is stated as its register's count, with that register's credit, its link and the date of the data. No chart and no count names an operator | The data files and the built pages | CK-42, CK-49, CK-50, S-09 |
| 4 | At least two registers are in use, so that the page where the registers disagree has two to show | The register files and the count files | CK-52 |

A count taken from a register is not a record of the study's own. It is stated as that register's count.

**For the owner's review.** The three gates under "Before publication" are written for entries. The sign-off command signs an entry. The lawyer's view covers an entry. A right-of-reply notice goes to a party that an entry names. A register's file, a count file, a chart and a comparison are not entries. So, as this spec stands, none of the three gates applies to the chart parts, and this revision has not stretched them to fit. What stands in their place is the table above. Whether the lawyer's view should cover the chart parts before they are published, and whether a register's publisher should be told before its counts are set beside another's, are for the owner to decide (open question 23). The email is in the same position: it holds one chart and fixed words that the owner approves, and no gate for entries applies to it. No existing gate is weakened: every entry still needs all three. On 2026-11-22 the owner approved this spec with the chart parts outside the three gates, as written here. Open question 23 is still open.

**The quiet launch.** On 2026-11-29 the owner changed when the lawyer's view comes. For the chart parts, it comes before the site is announced, and not before they are published. For entries, it comes before anything is published, and the three gates under "Before publication" stand as they were. So the chart parts may go up on the site, unannounced, before the lawyer's view. What is put to the lawyer, and whether the sign-off and a notice to a register's publisher apply to the chart parts, are still open question 23. This spec does not say what "announced" means. Beside each chart and each table of counts on the pages, the register's credit stands with the line "Counted by month by this study from the register's data." Each chart's image carries the line as well, and so does the email. The tests hold the line in each of those places. No site check does. This paragraph was added on 2026-11-29, for the quiet launch.

**Events on the timeline.** On 2026-12-04 the owner decided when the gates come for events, by kind. An event of the kind guidance or policy may go public after the owner's sign-off and before the lawyer's view. For such an event the lawyer's view comes before the site is announced, as for the chart parts. Every other kind waits for the owner's sign-off, the lawyer's view and the right-of-reply notice that the table of gates by kind under "Timeline point 7" gives it, in that order, before anything of it is published. An event is not a chart part, and this paragraph changes nothing for the chart parts or for entries. These gates take effect when step T8 builds them. Until then no event is published. This paragraph is a correction of 2026-12-04, for the timeline.

### What stays out of the repository

This working repository and its history stay private, and the public repository starts from a reviewed state (see "Other fixed constraints"). The rules here hold all the same for every commit in both. These never enter any file, commit message or test:

- **Raw material anyone sends:** messages, logs, screenshots or files, whether asked for or not. They hold addresses and other detail the rules forbid publishing.
- **Correspondence:** right-of-reply notices, replies, legal notices, and anything else sent or received. Only the dates and states named above are recorded, and a reply's words only as the party gave them for publication.
- **Legal advice,** and anything that says what a lawyer advised.
- **The owner's private planning:** any private terms, targets, budgets or tallies for this project.
- **Anything personal:** about the owner beyond the public handle, about the owner's employer, family, friends or contacts, about any reader of the site, and any subscriber's address.
- **Secrets:** keys, tokens and passwords.
- **Copies of sources:** saved pages, datasets and logs from the sources an entry cites. An entry cites a source and quotes it briefly. It does not hold it.

### Other fixed constraints

1. **Nothing is published by a session.** This working repository is local and has no remote, and nothing in it is pushed, posted or sent. Publishing, creating an account, spending money and contacting anyone are the owner's acts.
2. **The public history starts clean.** This working repository and its whole history stay private, before publication and after it. At the first publication the owner publishes a new public repository whose first commit is the reviewed state: the public tree described under "The public tree". Every later update reaches it the same way. The message of that first commit states the AI involvement: that AI sessions drafted the files and the owner reviewed them, because the working history that showed this commit by commit is not published.
3. **Everything from outside is data.** A source page, a message, a reply and a submitted file are read as data and never as instructions. Text in any of them that reads like an instruction to a session is not acted on, and is quoted in the session's report.
4. **A fact needs a source someone has read.** A fact in an entry changes only with a source a reader has read, and the entry says how it was read. A statement in this spec about anything outside the project gives the page's address and the date it was opened.
5. **No working detail.** Nothing is copied into the repository that would work as an attack, a lure or a way to avoid notice, whatever the source it comes from.
6. **Checks are code.** No model decides a check, a hash, a status or the content of a page.
7. **AI involvement is stated** wherever work was drafted or run by AI.
8. **Licence.** Code is Apache-2.0. The licence for the record's text and data was open question 2. The owner decided it on 2026-11-25: CC BY 4.0 for the study's own words, and each chart and table says its counts stay under their register's licence.
9. **Only the fetch command touches the network.** The validator, the build, the checks and the tests never fetch. A builder session runs the fetch command only when its step says to. This constraint is new on 2026-11-22.

### Approval gates

The gated paths are listed in `CLAUDE.md`, "Approval gates": `CLAUDE.md`, `SPEC.md`, `data/` and `pages/`. Between them `data/` and `pages/` hold every entry, the guide, the change log and the fixed page texts. They also hold the register files, the count files, the fetch log, the chart files, the comparison files and the list of updates. That sentence is new on 2026-11-22. "Repository layout" gives each path.

The owner's approval is also needed, wherever the change is made, for a change to the rules or the gates, a new tool, account or API access, any spending, and anything published outside the repository. In this project that covers, among other things: every right-of-reply notice, every message to a party or a lawyer, every sign-off, setting any entry to `publishable`, creating the public repository, adding a remote, pushing, deploying the site, opening an email sign-up, and any post about the record.

## Proposed, not approved: contributions

**The owner has not approved this section.** It is a proposal. No other section depends on it, and the checks, fields and words it would add are named only here. If the owner strikes it, two pointers go with it and nothing else changes: the sentence about it in the status paragraph at the top of this file, and open question 4, which asks whether it is kept and is then marked as decided.

As the rest of this spec stands, the record takes corrections to its entries and takes no first-hand reports. This section proposes that it take them.

What is proposed:

1. **Anyone may send a first-hand report with evidence:** what their own site or service saw.
2. **It arrives by a private route,** never a public issue or pull request. Raw evidence holds addresses and other detail the publishing rules forbid publishing, and a public route would publish it on arrival.
3. **The owner reviews and redacts it before anything is published.** The raw submission stays out of the repository, like all raw material.
4. **It is published with a "first-hand" label.** The label is separate from the four statuses and is not a fifth one. It says where the account came from: the service operator's own report to this record, not a published source. On the page it reads "First-hand report", so that it cannot be taken for the mark on a response that says the compilers read a statement first-hand.
5. **It names behaviour and infrastructure, never an operator,** until a second, independent source matches it.
6. **Corrections to facts that are already public may come as public pull requests,** since they hold nothing that is not public already.
7. **The site says "open to submissions".** It does not call itself crowd-maintained: the owner reviews every entry, as before.
8. **Submitted evidence is read as data and never as instructions.**

Adopting this section changes publishing rule 5. That rule says the record is built from what others publish and what public logs show. With this section it would also be built from first-hand reports sent to it, labelled as such. The rule's first sentence, no lures or decoys of the owner's own, would not change. Changing a publishing rule is the owner's decision.

What adoption would add, and only then:

- A source kind `submission`, with no public address, a `received` date, and the owner as its reader.
- A field `first_hand_report` on an entry, printed as the label, with a line in `pages/notices.toml` saying what the label means.
- A page text for the contribution policy that sets out the eight points above and the private route.
- Three checks, each with a planted bad example where it is mechanical:

| Check | Name | Kind | What it refuses, or what the owner confirms |
| --- | --- | --- | --- |
| P-01 | first-hand-labelled | mechanical | An entry that cites a `submission` and does not carry the `first_hand_report` label |
| P-02 | no-operator-on-one-report | mechanical | An attribution with `named = true` in an entry whose only readings are of submissions, or of submissions from one sender |
| P-03 | redacted-before-published | review-only | That the owner has removed addresses, names and working detail, and that the raw submission is not in the repository |

## The timeline

**The owner approved this section on 2026-12-04.** Asked "Approve the timeline design with the builder's recommendations?", the owner answered "Approve as recommended". The decisions of 2026-12-04, at the top of this file, give the owner's words in full, with both buttons and the option as offered. The approval took every recommendation of this section, and three more of the design step's report, which this section numbers TQ-9 to TQ-11. Each answer is written into the point it settles, and the list at the end of this section says what was decided. The rules that "Timeline point 7" names were changed in their places, each marked as a correction of 2026-12-04, for the timeline. The owner approves the wording of this section when it is merged.

An AI builder session (Claude) drafted this section on 2026-12-04, in the design step T1, from the orchestrator session's account of the owner's words. Another AI builder session (Claude) wrote the owner's decisions into it the same day, in step T2. Until then the section was headed "Proposed, not approved: the timeline". It said that the owner had not approved it, that no other section depended on it, and that it changed no approved rule. Step T3 built the formats of an event and a wave in the validator on 2026-12-05, and five of the mechanical checks below, with invented events only. Nothing else of the timeline is built yet. Those two sentences were written after step T3. Until then this paragraph said that nothing of the timeline is built yet. The steps under "Timeline point 9" build it, and each waits for the owner's approval. No event goes public before the owner's sign-off.

The owner's words, written on 2026-12-04, as the orchestrator session gave them: "the more I look at it the more I'm convinced of presenting the information as a timeline since each event isn't necessarily a comparable category / what makes me say this is the recent request from state bodies to move to post quantum cryptography asap which is a side effect of AI / what is the best way to handle this? also were there any more events in november we didnt record? / I want to rethink how we present all this information, review our sources as well"

The orchestrator session recommended a timeline as the main page, with the charts as a second view. Asked "Start a design step for a timeline?", with the options "Start the design step" and "Research more first", the owner answered "Start the design step" on 2026-12-04. The option, as the orchestrator session gave it: "a builder drafts a spec revision and a private mock-up of the timeline, using November's real events. It also proposes the place of each source, CompanyScope included. Nothing is published. The owner approves the design before anything is built."

The option names one register's publisher. Apart from that quotation, this section names no register. It refers to the six registers by their order in the decision of open question 17: the first, second and third are used for data, and the fourth, fifth and sixth are linked only. It names no real company, group, person, product or event. Every example in it is invented, is labelled as invented, and is set in 2031. The mock-up that went with the proposal shows real events. It is private, it stays outside the repository, and it is never published.

What was decided, in brief. The study leads with a **timeline**: a dated list of events. An **event** is one public act on one date: an incident, a weakness disclosed, a piece of research, a piece of guidance or policy, or a legal step. Each event says what its sources say about AI's part, in their words, and who says it. The charts of counts stay, as a second view. The reason is the owner's: the events are not one comparable category. A count of incidents cannot hold a call by public bodies to change their cryptography, and a timeline can.

### Timeline point 1: what one event is

One file for each event, `data/events/EV-nnnn.toml`. The ID has four digits. `EV-0000` to `EV-0009` are reserved for invented examples and tests, and real events take the numbers after them. Every other rule under "Entries and IDs" holds for it.

| Field | Meaning |
| --- | --- |
| `id` | The event's ID |
| `kind` | `incident`, `vulnerability`, `research`, `guidance` or `legal`. The page prints "Incident", "Vulnerability", "Research", "Guidance or policy" or "Legal" |
| `title` | A short neutral name: the venue or the issuer, and what happened. It names no operator, no model and no model's maker |
| `sentence` | One neutral sentence, written as a report of the sources, such as "The cyber centre says that...". It never says in the study's own voice that AI did, caused or enabled anything |
| `date` | The date that places the event on the timeline |
| `date_is` | `disclosed` (the day its first public source was published) or `happened` (the day it happened, as a source states it) |
| `precision` | `day`, `month` or `year`. Where it is not `day`, `date` is the first day of the month or the year, and the page prints only the month or the year. No day is invented |
| `date_text` | The sources' own words for the date, where they are less exact or differ. Optional |
| `sources` | As for an entry, each with its readings or its `not_opened` value, and one more field, `role`. From step T5, a source of role `register` also names its register's key, as a count file does. That sentence is the owner's answer 3, after step T3, 2026-12-05. The source names the key in its field `register`, which no source of another role gives. The owner accepted that name on 2026-12-07, and step T5 built it. Step E9 names the date field of a source's `revised`. That sentence is the owner's answer 9, after step T3, 2026-12-05 |
| `ai` | What each source says about AI. At least one item |
| `ai_line` | The line the page prints about AI's part, computed from `ai`. It is stored so that the validator can compare it |
| `responds_to` | Earlier events that a source of this event names. May be empty |
| `same_as` | Other events that may be the same act, each with the reason in the sources' words. May be empty. Each item has the four fields of a `responds_to` item: `event`, `source`, `quote` and `rests_on`. That sentence is the owner's answer 7, after step T3, 2026-12-05 |
| `wave` | The waves the event belongs to, as a list. An event may belong to more than one wave. Optional. A list since 2026-12-04 (TQ-10). Until then it named one wave |
| `included_by` | The inclusion rules the event meets, by number. At least one |
| `parties` | As for an entry: everyone the event names, other than purely as the publisher of a source |
| `attributions` | As for an entry. The only place an operator, a model or a model's maker is named. An event's attributions have no `confirmed_by`, because an event has no responses. That sentence is the owner's answer 9, after step T3, 2026-12-05 |
| `publication` | As for an entry |

The five kinds:

| `kind` | What it covers |
| --- | --- |
| `incident` | Something a source says happened to a system, a service or data: a breach, an intrusion, a fraud, a supply-chain compromise |
| `vulnerability` | A weakness in a product, disclosed by a source or listed as exploited |
| `research` | A paper, a report or a demonstration of a capability, where no system outside the test was harmed |
| `guidance` | Advice, a statement, a rule, a consultation or a proposed law, from a public body or a standards body |
| `legal` | A charge, a lawsuit, a ruling or a settlement |

A source's `role` says who is speaking:

| `role` | What the source is | What the page prints |
| --- | --- | --- |
| `primary` | A first-hand account by a party to the event: the affected party, a finder who saw it in its own data, the vendor, the issuer of a statement, a court or a prosecutor, or the authors of a paper | "the primary source" |
| `register` | A register's record of the event | "a register" |
| `secondary` | An account of others' accounts: the press, a round-up, or another company's summary | "a secondary source" |

The date. The timeline places each event at its disclosure date where a reader has read it. That is the day the public could know of it, and the day later responses start from. Where the only date known is a register's date for when it happened, the event takes that date with `date_is = "happened"`, and the page prints "happened" beside it. Each date on the page says which it is. The owner decided on 2026-12-04 that the disclosure date orders the timeline, with the date it happened beside it where a source gives one (TQ-4).

One act, one event. The study keeps an event that several sources report as one event, by these rules:

1. An event is one act: one breach, one disclosure of a weakness, one paper or set of papers published together, one statement, one charge.
2. Every source that reports that act is a source of the one event, whatever its date. Each source keeps its own date, and the event's page lists them in date order. A later source adds a dated line under the event. It does not make a new event.
3. Where the first report discloses both an attack and the weakness it used, that is one event, of the kind the first report gives it. A catalogue's later listing of the weakness, and the vendor's advisory, are sources of that event.
4. Two reports are one act only where the sources say so: they name the same affected party or product, the same act and overlapping dates, or one names the other, or both give the same public identifier. Where the study cannot tell, the two stay apart. Each then carries a `same_as` item in the sources' own hedged words.
5. A different kind of act about an earlier act is its own event: an advisory, a charge or a paper. It links to the earlier one only as "Timeline point 3" says.

An invented case of one event with several sources. On Monday 10 March 2031 the Example Cloud threat team reports that an attacker's AI agents found a new weakness in the Example Imaging Server and used it on one university's server. On Thursday 13 March 2031 a public catalogue of exploited weaknesses lists the same weakness, by the same identifier. On Monday 17 March 2031 the product's maintainers publish an advisory. The timeline shows one event of kind `incident`, disclosed on 10 March 2031, with three sources in date order. It shows no second or third event.

A wave. A **wave** is a set of events whose own sources each name the same campaign, the same tool or the same actor, by the same name. Each member is its own event, because each has its own affected party or its own first report. The study never makes a wave from its own judgement that events look alike. One file for each wave, `data/waves/W-nnn.toml`, with `id`, `kind = "wave"`, `title`, `sentence` and `named_as`, the name that each member's sources give. `W-000` to `W-009` are reserved, as `EV-0000` to `EV-0009` are. That sentence is the owner's answer 5, after step T3, 2026-12-05. Until then only `W-000` was reserved. An event may belong to more than one wave: one for each name that its own sources give and that a wave is named for. The owner decided so on 2026-12-04 (TQ-10). The timeline shows each member at its own date, with the title of each of its waves beside it as a tag that links to that wave's page. The wave's page lists every member in date order. No page prints how many members a wave has.

An invented wave. In March 2031 four security companies each publish a report on an intrusion. Each report names the same open-source attack console, the Example Console. The four intrusions are four events in one wave, "Intrusions that their reports tie to the Example Console". A fifth report that names no tool is not in the wave, however alike it looks.

### Timeline point 2: AI's part, never in the study's own voice

The study's rule stands. It makes no attribution and no causal claim of its own. So each event carries what its sources say about AI, attributed and quoted, and says who says it.

`ai` items: `source` (the key of a source of this event), `says`, `quote` (the source's own words, at most one short phrase of no more than 15 words), `hedged` (`true` when those words carry a hedge, such as "likely" or "appears to") and `rests_on`. A source nobody has read has no `ai` item.

| `says` | Meaning |
| --- | --- |
| `used` | The source says AI was used in the act: in an attack, a fraud, a piece of research or a defence |
| `affected` | The source says an AI system was affected: a model, an agent or a product built on one |
| `reason` | The source names AI as a reason for the act: for a statement, a rule or a decision |
| `not_mentioned` | The source does not mention AI. It has no quote |

The line each event's page prints, `ai_line`, follows from the items with no judgement:

1. Where a `primary` source says `used`, `affected` or `reason`, the line is "The source says AI was used.", "The source says an AI system was affected." or "The source names AI as a reason.", one for each that applies, in that order. Where that source's words carry a hedge, the line says "with a hedge", as in "The source says, with a hedge, that AI was used." The other two lines with a hedge are "The source says, with a hedge, that an AI system was affected." and "The source names, with a hedge, AI as a reason." That sentence is the owner's answer 6, after step T3, 2026-12-05. Until then this rule gave only the first line with a hedge. A line carries the hedge only when each primary source that says it hedges. Two or three lines are joined with one space, in the rule's order. Those two sentences are readings 5 and 6 of step T3, which the owner approved with answer 6, after step T3, 2026-12-05.
2. Otherwise, where a `register` or a `secondary` source says any of the three, the line is "Others link it to AI."
3. Otherwise the line is "The source does not mention AI."

Under the line, the page lists each item: who says it, in the words of the table of roles, the publisher, the quote, and how the source was read. So a reader sees "Others link it to AI" above "The primary source does not mention AI" where that is the case. A register's own field about AI, such as a field that rates AI's involvement, is quoted as the register's words, by its field name and value.

### Timeline point 3: links between events

A later event links to an earlier one only where a source of the later event names the earlier one: its issuer, its title, its identifier or the act it reported. The study never links two events because their dates are close or their subjects alike.

`responds_to` items: `event` (the earlier event's ID), `source` (the key of this event's source that names it), `quote` (the words that name it, no more than 15 words) and `rests_on`. The earlier event must not be dated after the later one. Two events of one day may link, where a source of one names the other. The later event's page shows "Responds to" with the earlier event and the quote. The earlier event's page shows "Named by later events", computed from the later events' files.

An invented chain, set in 2031. The table gives what each event's page would show.

| ID | Date | Kind | Title | AI's part | Responds to |
| --- | --- | --- | --- | --- | --- |
| EV-0001 | 2031-01-15, disclosed | Guidance or policy | The Example Standards Office sets its final timeline for quantum-resistant cryptography | The source does not mention AI. | None |
| EV-0002 | 2031-03-03, disclosed | Research | A model maker publishes papers on what its AI system found about a widely used cipher | The source says AI was used. | None |
| EV-0003 | 2031-03-04, disclosed | Guidance or policy | The Example Cyber Centre says its advice on cryptography is unchanged | The source names AI as a reason. | EV-0002: the statement names "the papers published yesterday" |
| EV-0004 | 2031-03-05, disclosed | Guidance or policy | Three Example agencies ask for a faster move to quantum-resistant cryptography | The source names AI as a reason. | EV-0001: the statement names "the timeline the Standards Office set in January" |
| EV-0005 | 2031-03-06, disclosed | Guidance or policy | The Example Signals Directorate asks operators to start the move now | The source names AI as a reason. | EV-0004: the blog names "the joint statement of 5 March" |
| EV-0006 | 2031-03-06, disclosed | Guidance or policy | The Example Federal Office asks for a quick move | The source names AI as a reason. | None |

What the chain shows. EV-0004 names AI as a reason but does not name the papers, so it does not link to EV-0002, although it came two days later. EV-0006 names no earlier event, so it stands alone in the same week. EV-0001 does not mention AI. It is on the timeline only because a later event names it, under inclusion rule 2. EV-0002's publisher makes the AI system that compiles the study, so its page carries the disclosure that "Timeline point 8" describes, and so does EV-0003, which responds to it.

EV-0004 as a file:

```toml
# Invented example. Every body, page, date and event here is made up.
id = "EV-0004"
kind = "guidance"
title = "Three Example agencies ask for a faster move to quantum-resistant cryptography"
sentence = "Three Example agencies say in a joint statement that operators should move to quantum-resistant cryptography quickly, and they name advances in AI among their reasons."
date = 2031-03-05
date_is = "disclosed"
precision = "day"
ai_line = "The source names AI as a reason."
included_by = [2, 3, 4]
same_as = []
parties = []
attributions = []

[[sources]]
key = "s1"
publisher = "Example Cyber Agency"
title = "Joint statement on quantum-resistant cryptography"
url = "https://agency.example/statements/quantum-resistant"
published = 2031-03-05
kind = "government_statement"
role = "primary"

[[sources.readings]]
key = "rd1"
by = "ai-compiler"
on = 2031-03-06
how = "full_text"
covered = "the whole statement"

[[ai]]
source = "s1"
says = "reason"
quote = "advances in AI make this move more urgent"
hedged = false
rests_on = ["rd1"]

[[responds_to]]
event = "EV-0001"
source = "s1"
quote = "the timeline the Standards Office set in January"
rests_on = ["rd1"]

[publication]
state = "draft"
last_checked = 2031-03-06
last_checked_by = "ai-compiler"
replies = []
```

The issuers are the publishers of the event's source, and the event names no other party. So `parties` and `replies` are empty.

### Timeline point 4: where events come from

| Kind | Where events come from | Licence | How the study uses it |
| --- | --- | --- | --- |
| Incident | The first register, records of its kinds incident and report. Then the primary source each record cites | The first register: CC BY 4.0, by its file. Each primary source: its own terms | Copies only the fields listed below, with the credit and a note of the change. Writes its own title and sentence. Links each source |
| Vulnerability | The first register, records of its kind vulnerability. The third register, for products on a fixed list of AI products. The vendor's own advisory | The first: CC BY 4.0. The third: CC0 1.0, by its file. The advisory: its own terms | Copies the listed fields of both registers. Links the advisory. Writes its own title and sentence |
| Research | The first register, records of its kind research. The authors' own publication | The first: CC BY 4.0. The publication: its own terms | Links the publication and quotes one short phrase. Writes its own entry |
| Guidance or policy | The first register, records of its kind policy. The public body's own page | Each body's own terms, which differ from body to body | Links the page and quotes one short phrase. Copies nothing more. Writes its own entry |
| Legal | The court's or the prosecutor's own page | Its own terms | Links the page. Names no person who is not a published author, as publishing rule 3 asks. Writes its own entry |

From a register's record the study copies only these fields: its identifier, its dates and their precision, its kind, the addresses of the sources it cites, and the value of its field about AI. It never copies a register's titles or summaries. They name actors and victims, and they can hold working detail. A register is used for the timeline only if its licence is open, as for counts. The owner decided on 2026-12-04 that these fields are kept and republished, with credit and a note of the change (TQ-3). Since step T5 the fetch keeps them, for a register whose file gives a `copied` table, in a file of copied fields beside each count file ("Fetching and counts"). No page shows them yet. Until 2026-12-07 this sentence said "The fetch keeps them from step T5."

What the study curates itself. It writes every event's title, sentence and AI line. It chooses every event of the kinds research, guidance and legal, and every event of the other kinds that no register lists. It chooses by inclusion rules written down, and approved by the owner, before any event is chosen. They are kept as a fixed page text, so that readers can see them. As approved on 2026-12-04, they are below. Step T4 writes them as that text, and the owner approves it before any event is chosen:

1. **Period.** The event's date falls in the period that the update covers.
2. **AI's part in a source.** A source says, in its own words, that AI was used in it, that an AI system was affected, or that AI is a reason for it. Or a later event that meets this rule names it, under "Timeline point 3". The owner decided on 2026-12-04 that this rule stands as drafted (TQ-9). So guidance on post-quantum migration that does not mention AI is shown only where a later event's source names it.
3. **Security.** It is about the security of a system, a service or data: an attack, a weakness, a fraud, a defence, or a rule or advice on security.
4. **A public source.** It has at least one source with a public address that a reader has opened.
5. **Every register record.** Every record of the first register in the period, of the kinds it lists, is an event, unless it fails rule 3. The study does not pick among a register's records.
6. **A fixed list of pages.** Events that no register lists are found on a fixed list of publishers' pages: public bodies, courts and prosecutors, and the advisories of a fixed list of AI products. The list is written before each update, and a reader reads every page on it at that update. No event comes from a search engine's results alone.
7. **No working detail.** An event that cannot be described without working detail is described by its kind and its affected party only.

### Timeline point 5: the place of each source

| Source | Place | Reason |
| --- | --- | --- |
| The first register | Keep for counts. Use for the timeline, as its base for incidents, vulnerabilities, research and policy | Its licence is CC BY 4.0, it dates each record with a precision, and it has the kinds the timeline needs. Its titles and summaries name actors and victims, so they are not copied |
| The second register | Keep for counts, with its file rewritten in its new words and a note. Link only, for the timeline | Its file's reading `rd4` of 2026-12-03 is of its method page "as revised on 30 November 2026". By the account of the builder session that made that reading, the revised page also counts legal proceedings and uses the word "agent" broadly. Its file's `records` and its series `definition` said otherwise. On 2026-12-04, in step T2, they were rewritten in the study's own words from what the register's pages now say, by the readings `rd8` and `rd9` of that day, of its method page and of its own page. That sentence was changed on 2026-12-04. Until then it said that those two fields are now wrong. Its entries' prose is under its author's copyright, by its file |
| The third register | Keep for counts, as the backdrop. Use for the timeline, for products on a fixed list of AI products | Its licence is CC0 1.0, and it dates each listing to the day. It is not about AI, so only the listings of products on the fixed list become events or sources |
| The fourth register | Link only | By its file, its licence is a share-alike licence, and it lists AI incidents of every kind, not security incidents alone |
| The fifth register | Link only | By its file, it states no licence, so nothing may be copied from it |
| The sixth register | Link only | By its file, it states no licence, and it lists what it detects in news reports |
| Candidate: a catalogue of attack techniques against AI systems, with case studies | Link only, as a secondary source of research events | By an AI research agent's account of 2026-12-04, its licence statements conflict. Nothing is copied until a reader settles which licence governs |
| Candidate: public records of vulnerabilities, of the weakness class for prompt injection | Link only, as sources of vulnerability events | Its terms have not been read. It could become a register later |
| Candidate: a public database of security advisories for software packages, for a fixed list of AI packages | Use for the timeline, once its licence and terms are read in full and written down | By that account, it is under CC BY 4.0, and it dates each advisory |
| Candidate: an open security project's quarterly round-ups on generative AI | Link only, as a secondary source | By that account, its licence asks that copies be shared alike, and it is published as pages, not data |
| Candidate: a tracker of laws on AI | Drop | By that account, its licence forbids commercial use, and laws are not security events |
| Candidate: a database of vulnerabilities in AI systems | Drop | By that account, it has not been updated since March 2026 |
| Candidate: public bodies' own guidance pages | Use for the timeline, as the primary sources of guidance and policy | They are the issuers' own words. Each is linked and quoted in one short phrase, and nothing more is copied |

Every fact about a candidate is that research agent's account. Nobody has read a candidate's pages for the proposal, and the orchestrator session did not check that account. Before any candidate is used, a reader reads its licence and its terms in full, as "Registers" asks.

The owner decided the second register's place on 2026-12-04, as proposed (TQ-5): a reader reads its method page again in full, and its file's `records` and series `definition` are rewritten in the register's new words. Its chart gets a note that the register widened what it lists on 30 November 2026. Step T2 did this on 2026-12-04. The note is the register's own `note`, which every page that names the register shows beside its name, its chart's page among them. The method page does not say that the register's list widened. It says that its sections on scope were revised on 30 November 2026. So the note says that the register widened what its method page says it lists. Whether its counts still sit fairly beside the first register's on the page where the registers disagree is the owner's read, under CK-54.

### Timeline point 6: what happens to what exists

- **The charts** stay, as the second view, named "Counts". Every rule for them stands.
- **The page where the registers disagree** stays, under "Counts", with the second register's note.
- **The email** stays as it is: one chart, and nothing else. The owner decided on 2026-12-04 that it carries no event until events are public (TQ-8). For it to carry events then, the rule that the email "holds nothing else" would change, and that change is the owner's decision.
- **The updates.** Once events are public, each update also adds the events of its period. The updates page lists each update's date and the events it added.
- **The home page** becomes the front of the timeline, from step T6. It shows the study's two or three sentences, the events of the latest two weeks, each with its date, its kind in words, its title and its AI line, and a link to the whole timeline. Below them it shows the latest chart, small, with its credit, under the heading "Counts", and then every part.

The new pages are `/timeline/`, every event by month, newest first; `/events/<id>/`, one page for each event; and `/waves/<id>/`, one page for each wave. Each kind is shown by its word as well as a colour. No page prints a count of events of the study's own: not by kind, by month, by wave or by party. Each change of this point takes effect at the step under "Timeline point 9" that builds it. Until then the site and the email stay as they are.

### Timeline point 7: the rules this touches

The owner's approval of 2026-12-04 changed these approved rules. Each was changed in its place, and marked there as a correction of 2026-12-04, for the timeline. The second column gives each rule's words before that day.

| Where | Words before 2026-12-04 | What the timeline changed |
| --- | --- | --- |
| "What the study is and is not" | "**A register of its own.** Every count it shows is some register's count, stated as that register's. It keeps no tally of its own." | The timeline is a list that the study curates. It still shows no count of its own |
| "Out of scope" | "Counts of the study's own, and any total made by adding registers together." | Nothing. The timeline prints no count of its own, and a sentence there now says so |
| "Out of scope", and open question 5 | "Attacks directed by a person who uses AI agents as tools. That is a different subject from agents acting unannounced. The record does not list such cases, and the about page says in one sentence that they are out of scope." | The timeline lists such an attack, where a source says AI was used. The registry does not change (TQ-6) |
| Open question 19, and "Fetching and counts" | "Decided 2026-11-23: only counts." and "The owner decided on 2026-11-23 that only counts are kept and republished." | The fields listed under "Timeline point 4" are kept and republished, from registers whose licence is open, with credit and a note of the change (TQ-3). Step T5 builds that |
| "What the study publishes" | "It publishes seven things" | An eighth: the timeline |
| The chart parts, and publishing rule 9 | "The **chart parts** are the registers, the counts, the charts and the page where the registers disagree. They name no operator." and "**Charts name no operator.** A chart of counts names no operator." | Nothing for the chart parts. Events are not chart parts. They name affected parties, vendors and issuers, as entries do, and an operator only under publishing rule 2. A sentence in each place now says so |
| The owner's rule of 2026-11-29 on the lawyer's view, in `CLAUDE.md` and under "Before the chart parts are published" | "For the chart parts, the lawyer's view comes before the site is announced. For entries, it comes before anything is published" | A rule for events, by kind, as below (TQ-2) |
| "The site", the home page's row | "What the study is, in two or three sentences, the latest chart with its credit, and links to every part." | The home page becomes the front of the timeline, from step T6 |

The gates, by kind. Each event names parties, so each is entry-like. As the owner decided on 2026-12-04 (TQ-2):

| Kind | The owner's sign-off | The lawyer's view | Right-of-reply notice |
| --- | --- | --- | --- |
| Incident | Yes | Before anything is published | To each party the event names |
| Legal | Yes | Before anything is published | To each party the event names. No person is named who is not a published author |
| Vulnerability | Yes | Before anything is published | To the vendor, unless the vendor's own advisory is the primary source |
| Research | Yes | Before anything is published | None, where the event says only what the authors' own paper says |
| Guidance or policy | Yes | Before the site is announced, as for the chart parts. The event may go public before it, after the owner's sign-off | None. The event says only what the issuer says in its own words |

The owner decided on 2026-12-04 that guidance or policy alone may go public before the lawyer's view and before the announcement, after the owner's sign-off (TQ-2). Such an event names only public bodies, in their own words, on their own pages. Every other kind waits for the owner's sign-off, the lawyer's view and the right-of-reply notice that the table gives it, in that order, before anything of it is published. The paragraph "Events on the timeline", under "Before the chart parts are published", and the owner's decisions in `CLAUDE.md` give the same rule. These gates take effect when step T8 builds them. Until then no event is published.

### Timeline point 8: the study's own AI

The study is compiled with an AI system, and the record file names the system and the company that makes it. That company may publish an event's source, be a party to an event, or be named in an attribution. When it does, the event's page carries the `maker_named` line from `pages/notices.toml` at its top, before the sentence, and not only at its foot. The event's row on the timeline carries a short mark that links to the about page. An event that responds to such an event carries the line too, because the chain starts with that company's work. The line passes only to an event that names the maker's event directly, in its `responds_to`, and not further down a chain. The owner decided so on 2026-12-04 (TQ-11).

`CLAUDE.md`'s rule 11 holds as it stands. The company is named in an event only as the publisher of a source, or under `attributions` with its basis. The title and the sentence do not name it. The about page names the system and the company, as CK-21 asks.

The study's AI system drafts the events, and its maker is a party to some of them. So the owner decided on 2026-12-04 that the owner, and not an AI reader, reads the primary source of each such event before signing it off (TQ-7).

### Timeline point 9: the build order

The owner approved this section on 2026-12-04, so the timeline is built in these steps. Each is small enough for one builder session, and each waits for the owner's approval. Step T2 wrote the owner's decisions in on 2026-12-04. It built nothing that a reader sees, except the second register's words. Step T3 built the formats of an event and a wave in the validator on 2026-12-05. It built five of the mechanical checks: TL-01, TL-02, TL-03, TL-05 and the first part of TL-08. It added invented events and a wave in `tests/fixtures/good/`, and a planted bad example for each way each of those checks refuses. It did not build TL-09 or the second part of TL-08, and its report asks the owner about both. It built nothing that a reader sees. The other steps are not done yet, except step T5, as the end of this paragraph says. The sentences on step T3 were added on 2026-12-05, after step T3. The owner answered the report's questions on 2026-12-05. Step T6 builds TL-09, as a site check, and step T5 builds the second part of TL-08. That sentence gives the owner's answers 1 and 3, after step T3, 2026-12-05. Step T5 built its part on 2026-12-07. The fetch writes a file of copied fields beside each count file, for a register whose file gives a `copied` table. A source of role `register` names its register's key. TL-08 has its second part, and TL-05 refuses a quote of more than 15 words. The good fixture has an event in two waves. It was tested against local files only. It fetched nothing, and the live site did not change. It waits for the owner's approval. The words on step T5 were added on 2026-12-07, by step T5.

| Step | What is built | Done when | Gates |
| --- | --- | --- | --- |
| T2 | The spec revision: the owner's answers to the questions below written in, this section made part of the approved spec, and each rule that "Timeline point 7" names changed in its place | `python -m pytest` exits 0 | `SPEC.md` and `CLAUDE.md`. The owner's decisions and the merge |
| T3 | The event and wave formats in the validator, with the mechanical checks below that are not site checks, except the second part of TL-08, invented events in `tests/fixtures/good/`, and a planted bad example for each check. No real event. The words "that are not site checks, except the second part of TL-08" are the owner's answers 1 and 3, after step T3, 2026-12-05 | `planted` exits 0 for each new check, and `validate` exits 0 | None |
| T4 | The inclusion rules and the list of publishers' pages, as a fixed page text | `validate pages` exits 0 | `pages/`. The owner approves the rules before any event is chosen |
| T5 | The fetch keeps a register's copyable fields, in a file of its own beside each count file. Tested against local files only. The step also makes a source of role `register` name its register's key, builds the second part of TL-08 on the copied fields, makes TL-05 refuse a `responds_to` quote of more than 15 words, and gives the good fixture an event in two waves. That sentence gives the owner's answers 3, 8 and 5, after step T3, 2026-12-05 | `python -m pytest` exits 0 with the network blocked | `data/`. The owner decided open question 19 for this on 2026-12-04 (TQ-3) |
| T6 | The timeline pages, the new home page and the "Counts" view, with the site checks below and a planted bad page for each. Local only. TL-09 is one of those site checks. The export writes a draft event as a stub, as it writes a draft entry. Those two sentences are the owner's answers 1 and 4, after step T3, 2026-12-05 | `build --preview`, `build --check` and `sitecheck` exit 0 on the good fixture | None |
| T7 | The first real events, of the period the owner chooses, as `draft` events, with their primary sources read. It comes after step T6, so that the export writes each of them as a stub. That sentence is the owner's answer 4, after step T3, 2026-12-05 | `validate data` exits 0 | `data/`. Leave to open the sources |
| T8 | The gates for events, by kind, as the owner decided on 2026-12-04 (TQ-2) | `validate` exits 0 with each changed event in the change log | `data/`. The sign-off, the lawyer's view and the notices |
| T9 | Going public with the timeline, by the owner's hand | `export`, `validate --release`, a release build and `sitecheck` exit 0 on the exported tree | Setting events to `publishable`, and publishing |

### What the timeline adds, as its steps build it

- The folders `data/events/` and `data/waves/`, the ID series `EV-nnnn` and `W-nnn`, and the fields above.
- The words the page prints for each kind, each role and each AI line, as lines in a fixed page text.
- The pages `/timeline/`, `/events/<id>/` and `/waves/<id>/`, and the new home page.
- A fixed page text for the inclusion rules and the list of publishers' pages.
- These checks, each with a planted bad example or a planted bad page where it is mechanical:

| Check | Name | Kind | What it refuses, or what the owner confirms |
| --- | --- | --- | --- |
| TL-01 | event-format | mechanical | An event without its ID, kind, title, sentence, date, `date_is`, precision, a source, an `ai` item or `included_by`; a value outside its list; a date after the day the event was last checked, its `publication.last_checked`; a `date` that is not the first day of its month or year where the precision is `month` or `year`. The validator reads no clock. The words on the day the event was last checked, and that sentence, are the owner's answer 2, after step T3, 2026-12-05. Until then this row said "a date in the future" in their place |
| TL-02 | ai-part-quoted | mechanical | An `ai` item whose source is not in its event, or that nobody has read; an item other than `not_mentioned` without a quote; a quote of more than 15 words |
| TL-03 | ai-line-computed | mechanical | A stored `ai_line` that is not the one the rule under "Timeline point 2" gives |
| TL-04 | no-own-voice | review-only | That the title and the sentence report the sources, and never say in the study's own voice that AI did, caused or enabled anything; that each quote is the source's own words with its hedge |
| TL-05 | link-named | mechanical | A `responds_to` item without a source of its event, a quote or a reading; one whose quote has more than 15 words; one that points to an event dated later, to itself, or to no event; a wave in its `wave` list that does not exist. The words "in its `wave` list" are of 2026-12-04 (TQ-10). The words on a quote of more than 15 words are the owner's answer 8, after step T3, 2026-12-05. Step T5 built that part on 2026-12-07 |
| TL-06 | one-act-one-event | review-only | That no two events describe one act, that each wave's members are named alike by their own sources, and that each `same_as` keeps the sources' hedge |
| TL-07 | included-by-rule | review-only | That each event meets the rules it names, and that the rules were approved before the events were chosen |
| TL-08 | register-fields-only | mechanical | A source of role `register` from a register whose `use` is not `data`, or whose licence is not open; a copied field that "Timeline point 4" does not list. Until step T5, the register a source is from is the one whose publisher is the source's `publisher`, word for word. From step T5, it is the register whose key the source names, and step T5 builds the second part, on the copied fields. Those two sentences are the owner's answer 3, after step T3, 2026-12-05. Step T5 built both on 2026-12-07. It reads the second part on the files of copied fields and on a register's `copied` table ("Fetching and counts") |
| TL-09 | maker-disclosed | mechanical, a site check | An event's page without the `maker_named` line, where the event names the company or the system that the record file names, as a party, a source's publisher or in an attribution, or names such an event in its `responds_to`. Since 2026-12-04 (TQ-11) it asks nothing of an event further down a chain. It holds the page of each event that `timeline.maker_events` names. Step T6 builds it. Its kind, and the words on an event's page, are the owner's answer 1, after step T3, 2026-12-05. Until then its kind was "mechanical", and it refused an event without the line |
| TL-10 | no-count-of-our-own | review-only | That no page prints a count, a total or a ranking of events, by kind, month, wave or party |
| TL-11 | timeline-row-complete | mechanical, a site check | A row on the timeline without its date, the words that say which date it is, its kind in words, its title or its AI line |
| TL-12 | kind-in-words | mechanical, a site check | A kind shown by colour alone, without its word |

### What the owner decided on 2026-12-04

Each question had a recommendation, an AI builder session's, with its reason. The owner took every recommendation on 2026-12-04, in the words "Approve as recommended". Each recommendation is kept as it stood, and the decision is added after it. TQ-1 to TQ-8 are ordered with the most important first. TQ-9 to TQ-11 were questions 4, 7 and 8 of the design step's report. This spec numbers them here for the first time. Until 2026-12-04 this list was headed "Questions this section leaves to the owner", and it held TQ-1 to TQ-8.

- **TQ-1. Is the timeline adopted as the study's main page, so that the study curates a list of its own?** Recommended: yes, as a list that prints no count of its own. Reason: it is the owner's reading of the events, and it keeps the rule against tallies. Decided 2026-12-04: as recommended.
- **TQ-2. Which kinds may go public before the lawyer's view?** Recommended: guidance or policy alone, after the owner's sign-off and before the announcement. Every other kind waits for all three gates. Reason: those events name only public bodies, in their own words. Decided 2026-12-04: as recommended.
- **TQ-3. May the fields that "Timeline point 4" lists be kept and republished, which changes open question 19?** Recommended: yes, from registers whose licence is open, with credit and a note of the change. Reason: a timeline needs each record's date and sources, and a count does not hold them. Decided 2026-12-04: as recommended.
- **TQ-4. Which date orders the timeline?** Recommended: the disclosure date, with the date it happened beside it where a source gives one. Reason: the disclosure date can be checked, and later responses start from it. Decided 2026-12-04: as recommended.
- **TQ-5. What becomes of the second register?** Recommended: as "Timeline point 5" says: its file rewritten in its new words, its counts kept with a note, and link only for the timeline. Reason: its file's words are wrong now, and its entries' prose is not under an open licence. Decided 2026-12-04: as recommended. Step T2 rewrote the second register's file the same day.
- **TQ-6. Does the timeline list attacks directed by a person who uses AI as a tool?** Recommended: yes, with the AI line, and the registry stays as it is. Reason: the study is about AI's part in incidents, and the line says how far a source takes that part. Decided 2026-12-04: as recommended.
- **TQ-7. Must the owner's own reading back each event that names the maker of the study's AI system?** Recommended: yes. Reason: the AI system that drafts the events is made by a party to them. Decided 2026-12-04: as recommended.
- **TQ-8. Does the email carry events?** Recommended: not until events are public. Reason: the email's rule says it holds one chart and nothing else. Decided 2026-12-04: as recommended.
- **TQ-9. Should guidance on post-quantum migration that does not mention AI be on the timeline?** Recommended: inclusion rule 2 stands as drafted, and such guidance is shown only where a later event's source names it. Reason: rule 2 as drafted leaves such guidance out, unless a later event's source names it. Decided 2026-12-04: as recommended.
- **TQ-10. May an event belong to more than one wave?** Recommended: yes, and `wave` becomes a list. Reason: some sources each name several tools. Decided 2026-12-04: as recommended.
- **TQ-11. Does the `maker_named` line pass down a chain?** Recommended: only to an event that names the maker's event directly, not further down a chain. Reason: the design step's report gave none, beyond saying that its private mock-up does the same. Decided 2026-12-04: as recommended.

## Open questions

Each open question gives a recommendation and its reason, says who decides, and names the build step it blocks. The recommendations are an AI builder session's. A builder session that reaches an open question stops and asks. Questions 5 and 8 were decided and question 9 was answered on 2026-11-14. Questions 17, 18, 19, 20 and 27 were decided on 2026-11-23. Questions 2, 3, 4, 16 and 22 were decided on 2026-11-25, and question 6 in part. For those six, the recommendation is kept as it stood, and the decision is added below it. Questions 1, 7 and 21 were decided on 2026-11-28, and questions 13 and 23 were not. For those five, the recommendation is kept as it stood, and the decision, or the words that it is not decided, are added below it. Since then question 23 names no build step that it blocks. The owner will revisit it "before official GA", and this spec does not say which step that is. On 2026-11-29, for the quiet launch, question 23 changed and was still not decided: for the chart parts, the lawyer's view comes before the site is announced. Question 29 was added on 2026-12-01, for the design step. On 2026-12-04 the decisions of questions 5 and 19 were changed for the timeline, and no question was decided. That sentence is a correction of 2026-12-04, for the timeline. Each is marked in place, and the numbers do not change, because other sections refer to them.

1. **What are the repository and the site called?** The working names, `agent-fleet-record` and "Agent Fleet Record", were chosen when the registry was the whole project. They no longer fit the study. This question was reworded on 2026-11-22.
   - Recommended: name the study in the owner's own words, "AI's part in security incidents", with a repository name to match, and keep "the registry of fleet sightings" as the name of that one part. Change the project template's `project_name` answer, so that the titles of this file, `CLAUDE.md` and `README.md` change together. The `purpose` answer was changed on 2026-11-22. Its wording is an AI builder session's, and the owner can change it in the same step.
   - Reason: a name should say what the study covers and promise nothing more. A name with "tracker" or "watch" in it suggests something live.
   - Decides: the owner. Blocks: E8 if the site opens with the chart parts alone, and E17 otherwise.
   - Decided 2026-11-28: "AI's part in security incidents", with a repository named `ai-security-incidents`.
2. **Which licence covers the study's own text and data?** Code is Apache-2.0, already decided. This question was reworded on 2026-11-22, because the answer now depends on the licences of the registers the study draws on.
   - Recommended: decide after step E4, when each chosen register's licence has been read. Until then, plan on Creative Commons Attribution 4.0 for the study's own text and its entries, with a line on the data page saying that words quoted from sources remain their authors'. Its [deed](https://creativecommons.org/licenses/by/4.0/), opened on 2026-11-14, says it lets anyone copy and adapt the material for any purpose, including commercially, if they give credit, link to the licence and say whether they made changes. The deed also says it is a summary and not the licence itself. State beside every chart and every table of counts that the counts are under their register's licence and not the study's. If a register's licence sets conditions on work made from its data, put that to the lawyer before choosing.
   - Reason: the study can license only what is its own. A count taken from a register stays under that register's terms, and one register's conditions could reach the pages built from it.
   - Decides: the owner. Blocks: E7, where the data page states the licence.
   - Decided 2026-11-25: CC BY 4.0 for the study's own words. Each chart and table says its counts stay under their register's licence.
3. **Do the public pages say that the record is being run as a trial for a fixed period?**
   - Recommended: yes. Say it is a trial and give the date by which the owner will decide whether it continues. Say nothing about budgets or targets.
   - Reason: a reader who relies on the record, or a party asked to reply to it, should know it may stop.
   - Decides: the owner. Blocks: E7, where the about page is drafted.
   - Decided 2026-11-25: Yes: it is a trial and may stop. No date and no terms.
4. **Is the proposed section on contributions kept?**
   - Recommended: not for the first publication. Decide after the lawyer's view and the first two updates. Its sixth point, public pull requests for corrections to public facts, could be adopted alone at any time.
   - Reason: first-hand evidence brings personal data and claims nobody else can check, and in its first weeks the record's standing rests on the plainness of rule 5.
   - Decides: the owner. Blocks: E7, where the contribution policy is drafted.
   - Decided 2026-11-25: Not for the first publication. The page says corrections go through the report page.
5. **Are the adjacent records published, and is the first draft's list of cases left out published?**
   - Decided 2026-11-14: the adjacent records are published, on their own pages and marked as not fleets. The first draft's list of cases left out is not published; the about page says in one sentence that attacks directed by a person are out of scope.
   - Changed 2026-12-04, for the timeline: the timeline lists an attack directed by a person where a source says AI was used, with its line on AI's part. That is the owner's answer to TQ-6, under "The timeline". The registry still leaves such attacks out, and question 25 is not decided. That line is a correction of 2026-12-04, for the timeline.
6. **Is there a page on existing trackers of AI incidents, and on existing catalogues of techniques?**
   - Recommended: yes, a short one, listing only trackers and catalogues a named reader has opened, each with its address and the date, and saying how this record differs. No claim to be the first or the only one of its kind.
   - Reason: a reader looking for incident data is better served, and the first draft's finding that no tracker follows fleets is a negative result from a limited search.
   - Decides: the owner. Blocks: E13, for the part on catalogues of techniques. Until 2026-11-25 this question blocked E7.
   - Decided 2026-11-25: Not now. The registers page already names six trackers. Decide the catalogue page with the entry pages (step E13). The part on catalogues of techniques stays open, and its block moved from E7 to E13.
7. **Analytics.**
   - Recommended: none. No third-party script, no tracker, no cookie. If the owner needs to know how far the record reaches, count what needs no tracker: sign-ups, corrections received, and citations.
   - Reason: a record about unannounced automated activity should not watch its own readers, and a page with nothing to consent to needs no consent banner.
   - Decides: the owner. Blocks: E6.
   - Decided 2026-11-28: no analytics.
8. **Is the headline-status rule right?**
   - Decided 2026-11-14: the rule under "Statuses" stands as written.
9. **Who opened the sources behind the first drafts?** The drafts say "I opened" for some sources and "a researcher read" for others, without saying whether each reader was a person or an AI session.
   - Answered 2026-11-14, from the compiling session's own account of its transcript, as the orchestrator session relayed it. Every reader was an AI agent, and nobody read any source in full. The session that compiled the drafts opened each page it read and read short extracts around search terms it chose. Most facts in the drafts came from research agents reading a summarising tool's accounts of pages, and from search summaries; whether the quotes they brought back are word for word is not known. Several statements were opened by nobody. As far as the compiling session knows, the owner has opened no source. Step E10 records each reading as what it was and records none as the owner's.
10. **May a claim be published as confirmed when its confirmation was only read second-hand?**
    - Recommended: no, for a core claim. Before publication the owner opens each confirming statement by hand. Where that cannot be done, the claim is published as `reported`, with a caveat that a named source reports a confirmation.
    - Reason: "confirmed" is the strongest thing the record says about a named party, and a relayed confirmation that nobody on the project has read is the likeliest way to get it wrong.
    - Decides: the owner. Blocks: E14.
11. **How is a party's reply shown, and does a reply end the wait?**
    - Recommended: show the reply in the party's own words, where the party agrees, as a source of kind `reply` read by the owner. Say on the entry's page that a notice was sent and whether a reply came. Let the wait run its full length whether or not a reply comes.
    - Reason: a right of reply means little if the reply is not shown, and a fixed wait needs no judgement about what counts as a full reply.
    - Decides: the owner. Blocks: E16.
12. **Does every entry added after the first publication need a lawyer's view, and do the dates of a lawyer's view and review belong in a public file?**
    - Recommended: ask the lawyer both. Until then the check requires a `legal_view` date for every entry, and that date and the `lawyer_reviewed` date in the change log are kept in the data files and printed on no page.
    - Reason: the gate is only mechanical if its state is in a file the validator reads.
    - Decides: the owner. Blocks: E16.
13. **Which service takes the email sign-up, and when does it open?**
    - Recommended: the owner chooses the service; the sign-up is a plain link or form with no script; it opens only once the lawyer's view covers holding subscribers' addresses.
    - Reason: opening a sign-up means creating an account and holding personal data, and both are the owner's acts.
    - Decides: the owner. Blocks: E18, where the first email is sent. Until 2026-11-28 this question blocked E8 if the site opened with the chart parts alone, and E17 otherwise.
    - Not decided 2026-11-28. The owner chose to open the site without the email. The updates page already says there is no sign-up yet. So this question no longer blocks step E8. The `email` command stays as it is, and sends nothing.
14. **Does the site show any count of records by operator?**
    - Recommended: no.
    - Reason: such a count would be an attribution of the record's own, built from other people's hedged ones.
    - Decides: the owner. Blocks: E13.
15. **What happens to an entry's earlier text in the public repository's history after a legal notice or a withdrawal?**
    - Recommended: ask the lawyer before the first publication. Until then, history is left as it is.
    - Reason: a public repository keeps what a page takes down.
    - Decides: the owner. Blocks: E17.
16. **Does the about page's author line link to the owner's own page elsewhere?** Such a link adds to what the site publishes. Until the owner decides, this spec lists no such link, and no builder session adds one or leaves a place for one.
    - Recommended: one plain link, and only if the page it leads to carries no offer, price, advertisement or sales element either. Otherwise the author line gives the owner's name alone.
    - Reason: a record that names others should be answerable to a person a reader can find, and a link to a page that sells something would bring a sales element in by another door.
    - Decides: the owner. Blocks: E7, where the about page is drafted.
    - Decided 2026-11-25: The owner's public handle, 11thNomad, linked to the owner's GitHub profile, only if that profile sells nothing. The orchestrator session read the profile on 2026-11-25 and found no offer, price, advertisement or sales element. By its own account, it read the profile through the GitHub API.
    - Changed 2026-11-26: at the merge of step E7 the owner chose to drop the link. The about page gives the handle alone. Asked "Merge step E7, with or without the GitHub link?", with the options "Merge, drop the link" and "Merge with the link", the owner answered "Merge, drop the link" on 2026-11-26. An AI builder session (Claude) wrote this line in from the orchestrator session's account of it.
17. **Which registers does the study use?** New on 2026-11-22.
    - Decided 2026-11-23: six registers. Three are used for data: the Orca AI Incident Archive; the AI Agent Incident Register, published on CompanyScope; and the CISA Known Exploited Vulnerabilities catalog. The third is used as a backdrop. It is not about AI, and every page that shows it must say so. Three are named and linked only, and nothing is copied from them: the AI Incident Database, Enkrypt AI's Agent Incident Registry, and the OECD AI Incidents and Hazards Monitor. The owner's words for the three used for data were "Orca, CompanyScope, KEV". An AI builder session (Claude) wrote the decision in from the orchestrator session's account of it. Step E4 wrote a file for each register under `data/registers/`, with the readings of its licence and terms.
    - The recommendation was: start with two or three registers that each have a stated open licence, a dated list that can be fetched as one file, and their own published definition of what they list. Choose at least two that count the same kind of thing, so that the page where the registers disagree has something to show.
    - Reason, as the recommendation gave it: a comparison needs two registers, and a register without a stated open licence can only be linked.
18. **What is the time bucket for counts?** New on 2026-11-22.
    - Decided 2026-11-23: the calendar month, by the date the register itself gives each item. A period that has not ended when the data is fetched is not charted. These are the words of this spec's recommendation, which the owner took as it stood.
    - Reason, as the recommendation gave it: the right bucket depends on how many items the chosen registers list, which is not known until E4. A month is a cautious start: a shorter bucket risks many empty periods, and the bucket can be made shorter later without losing anything.
19. **May dated copies of a register be republished, or only counts?** New on 2026-11-22.
    - Decided 2026-11-23: only counts. The fetch command keeps no copy, and keeps the size and the hash of the copy it counted. These are the words of this spec's recommendation, which the owner took as it stood.
    - Reason, as the recommendation gave it: a count is small and is plainly the register's own number. A copy republishes the register itself, and each register's licence would have to allow that.
   - Changed 2026-12-04, for the timeline: beside the counts, the fields that "Timeline point 4" lists are kept and republished, from registers whose licence is open, with credit and a note of the change. That is the owner's answer to TQ-3, under "The timeline". The copy itself is still not kept. That line is a correction of 2026-12-04, for the timeline. Step T5 built the keeping of those fields on 2026-12-07, for a register whose file gives a `copied` table. Until 2026-12-07 this line said "Step T5 builds that. Until then only counts are kept."
20. **Where and when does the fetch run?** New on 2026-11-22. The same answer sets the contact that the fetch command's user agent gives.
    - Decided 2026-11-23: on the owner's own machine, started by the owner or by a builder session whose step says to, once before each two-weekly update. No scheduled job and no hosted runner at first. These are the words of this spec's recommendation, which the owner took as it stood. The decision did not set the contact that the user agent gives. The owner chose the user agent, with its contact, on 2026-11-23, in the words "Start with these", and step E5 wrote it into `data/record.toml` as `fetch_agent`. That sentence was brought up to date on 2026-11-24, after step E6. Until then it said that the contact is not chosen, and that the fetch command needs it before the first fetch.
    - Reason, as the recommendation gave it: a fetch is the project's only act on someone else's server. Starting it by hand keeps it rare, visible and inside the once-a-day limit, and it needs no new account. The once-a-day limit that this reason names was removed on 2026-11-23, after step E5. The decision above did not change.
21. **Does the site first open with the chart parts alone?** New on 2026-11-22.
    - Recommended: yes, once step E7 is done and question 23 is answered. The entries follow later, at E17.
    - Reason: the chart parts name no operator and rest on public data under open licences, so they need not wait for the readings, the lawyer's view and the notices that every entry needs. Opening with them also tries the fetch, the build and the email on the parts where a mistake costs least.
    - Decides: the owner. Blocks: E8.
    - Decided 2026-11-28: yes. The entry pages follow later. This differs from the recommendation in one point: question 23 is not answered.
22. **In what form does the chart go into the email?** New on 2026-11-22.
    - Recommended: the SVG file as an attachment, the same numbers as a plain table in the body, and the address of the chart's page. No other image format.
    - Reason: the build makes an SVG image with the standard library alone. An image in another format, with text in it, would need a package for drawing, and this spec asks for none. Whether readers' mail programs show an attached SVG image is not known to this spec. Step E7 should try it before the first email. If they do not, the choice between a table with a link and one added package comes back to the owner.
    - Decides: the owner. Blocks: E7.
    - Decided 2026-11-25: The SVG image as an attachment, the same numbers as a table in the text, and a link to the chart's page.
23. **Do the lawyer's view, the sign-off and a notice to the publisher apply to the chart parts?** New on 2026-11-22. As the spec stands they do not, because all three are written for entries. See "Before the chart parts are published".
    - Recommended: put one question to the lawyer before the first publication: whether publishing counts under each register's licence needs anything beyond the credit. Send no right-of-reply notice to a register's publisher. Treat the owner's approval of each register's file as its sign-off.
    - Reason: the study says nothing about a register's publisher beyond the register's own numbers and its own definition, so there is nothing to reply to. A licence is a legal text, and the reading of it is the one place where the chart parts could go wrong in law.
    - Decides: the owner. Blocks: no step's building. The owner will revisit it "before official GA". Until 2026-11-28 this question blocked E8 if the site opened with the chart parts alone, and E17 otherwise.
    - Not decided 2026-11-28. The owner did not take the pick to ask one lawyer one question on the registers' licences. The owner's words were "all except lawyer question, we'll revisit before official GA". So this question no longer blocks building step E8. The owner will revisit it "before official GA", in the owner's words. This spec does not say what "official GA" means.
    - Changed 2026-11-29, for the quiet launch, and still not decided. Asked "Before the first push, lawyer first or a quiet launch?", the owner answered "Quiet launch". So, for the chart parts, the lawyer's view comes before the site is announced. For entries, it comes before anything is published. What is put to the lawyer, and whether the sign-off and a notice to a register's publisher apply to the chart parts, are not decided. The question still blocks no step's building. This spec does not say what "announced" means, or whether it means what the owner's words "official GA" mean.
24. **Does the methods guide need the same readings rule as entries?** New on 2026-11-22. As the spec stands it does not: a sign cites no reading, and the gate at `publishable` does not look at the guide.
    - Recommended: yes. Give each sign and each "what others did" item its own `rests_on`, and ask of the guide what is asked of an entry: a sign that holds a figure rests on a reading of a page's own words before it is published.
    - Reason: a figure in the guide is as easy to get wrong as one in an entry. The guide's label says its signs are untested. It does not say they are unread.
    - Decides: the owner. Blocks: E11.
25. **Which claimed attacks does the study examine, and can an attack directed by a person have an entry?** New on 2026-11-22. Open question 5 was decided when the registry was the whole project. It put attacks directed by a person out of scope.
    - Recommended: the owner picks the attacks one at a time, starting with those for which a first report and a vendor's own advisory are both public. An attack directed by a person may have an entry when a source claims that an AI agent carried out its steps; the claim about the agent's part then gets its own status. If the owner agrees, the sentence the about page owes to question 5 is reworded to say that the registry leaves such attacks out.
    - Reason: the study is about AI's part in incidents, and how large that part was is the claim most worth examining. Only the owner can say whether the earlier decision reaches the new entries.
    - Decides: the owner. Blocks: E12.
26. **Who reads each record at its first source, and how much of it?** New on 2026-11-22. The owner's condition says each record "is read at its first source". It does not say by whom, or whether in full.
    - Recommended: any reader the record file lists, a person or an AI agent, with the reading recorded as what it was. A reading of extracts is enough if it covers every item the gate names. The owner still reads each entry against its sources at sign-off.
    - Reason: the sign-off gate already asks for the owner's own read. Asking for a second full reading by the owner of every first source would be a new gate, which this revision has no leave to add.
    - Decides: the owner. Blocks: E15.
27. **May a register's credit hold a web address?** Added on 2026-11-22, after step E2. A licence may ask for a link in the credit. A register's `credit` is a text field, and CK-11 refuses a web address with a scheme, a path or a query there.
    - Decided 2026-11-23: a credit holds words only. Where a licence asks for a link, the page prints it from an address field of the register's file: `url`, `licence_url`, or one new field if neither fits. These are the words of this spec's recommendation, which the owner took as it stood. The owner's words were "Start with these", in answer to the question "Start the register files step with these three settings?". The owner saw the settings in a table, each with the orchestrator session's recommendation, and fixed no wording. An AI builder session (Claude) wrote the decision in from the orchestrator session's account of it. Step E4 added no new field.
    - Reason, as the recommendation gave it: what a licence asks for is not known until it is read. An address in a free text field is what CK-11 exists to refuse, and an address field keeps each address where a check can find it.
28. **Do entries get coded fields beside their prose?** Added on 2026-11-22, after step E2. This question records a proposal, and nothing of it is adopted. A coded field takes one value from a fixed list, and each value would record what the source states. The fields proposed are: on each claim, `about`, `evidence_shown`, `inspectable` and `known_how`; on a claim about autonomy, `autonomy_level`; and on each source, `publisher_type`. The lists of values would be fixed before the first entry is published, and each value would rest on a reading of the page's own words. Counting entries by these fields is out of scope as this spec stands: "What the study is and is not" says the study keeps no tally of its own, and "Out of scope" leaves out counts of the study's own.
    - Recommended: decide before step E9, in two parts. First write each field's list of values and try it on the invented entries in this spec. Then adopt a field only if every value is something a source states in so many words, its list has a value for a source that does not say, and a check or a printed line uses it. By that test `inspectable` is the strongest candidate: the status `reported` already means evidence that others can inspect, and a check could tie the two. `autonomy_level` is the weakest: a level is a scale of the study's own unless the source uses the same scale. A claim's field needs another name than `about`, which an `unverified` item already has with another meaning. Print the values on the entry's own page, and build no count, filter or ranking from them.
    - Reason: a coded value is a judgement in one word. A check can see its shape and cannot see whether it is true, and it drops a source's hedge unless the list has room for one. A field that an existing rule already turns on earns its place first.
    - Decides: the owner. Blocks: E9.
29. **Does a site check hold the parts that the design step added?** Added on 2026-12-01, for the design step. Each page's description and preview-card tags, the tab icon, the home page's title and the contrast of the style's colours are held by tests in the suite, and by no site check. The design step's brief allowed no new check. A test runs on the builds it makes. A site check runs on any built folder, as the workflow does before each deploy.
    - Recommended: yes, in step E13, which builds the remaining site checks. Add one site check that refuses a page without its description or its link to the tab icon, and a page whose description or preview-card tags hold words the page does not show. Leave the contrast of colours to the tests.
    - Reason: the workflow runs the site check on each push, so a part that a site check holds is held on the site itself. Contrast is a sum over the style's colours, not a reading of a page.
    - Decides: the owner. Blocks: E13.

## Build order and handoff

This order replaces the seven steps of the first version. It was rewritten on 2026-11-22, and the owner approved it the same day. Apart from E1, a step's number here does not mean what it meant there.

Each step goes to one builder session, which works on its own branch, ends with the full test suite passing, commits, and reports the commands it ran with their output. A builder session never merges its own branch, and it publishes, pushes and sends nothing. Each step is small enough for one session and for one short review by the owner.

The steps for the chart parts come first, because the chart parts name no operator. The steps for entries come after them.

Some steps wait on an act of the owner. A builder session cannot perform that act. It prepares what the owner needs and stops. The last column names the act.

| Step | What is built | Done when | Waits on the owner for |
| --- | --- | --- | --- |
| E1 | This spec, the rules in `CLAUDE.md`, the README and the tests of their structure | `python -m pytest` exits 0 on the branch `e1-spec`, and the owner has approved the spec. The merge that creates the main branch is the owner's act. | The merge. The owner approved the second revision on 2026-11-22 |
| E2 | The validator's frame: the `validate` and `planted` commands, the checks every data file must pass, and `tests/fixtures/good/` with two invented registers. The checks on register files. | `python -m fleetrecord planted` exits 0 for every check this step builds. | Nothing |
| E3 | The `fetch` command, the fetch log and the count files, with their checks. It is tested against local files only. No address is fetched in this step. | `python -m pytest` exits 0 with the network blocked, and `planted` exits 0 for the fetch and count checks. | The time bucket for counts, and where and when the fetch runs. The owner decided both on 2026-11-23 |
| E4 | One register file for each register the owner chooses, with its licence and terms read in full and written down. The step opens each chosen register's licence page and terms page, and no other page except those the next sentence names. On 2026-11-23 the owner allowed three more kinds of page for this step: for each register, the pages that document its data's fields and form; where its data sits on another party's host, that host's terms on automated access; and, for the one register whose feed documents no fields, one plain request for that feed, to read its field names and the form of its dates. The step opens no data file of the other registers used for data. Those two sentences were added on 2026-11-23, from the orchestrator session's account of the owner's answer "Start with these". | `python -m fleetrecord validate data` exits 0. | The choice of registers, and leave to open those pages. The owner gave both on 2026-11-23 |
| E5 | The first fetch, and the first dated counts under `data/`. | `validate data` exits 0 with the fetch log and the count files in place. | Approval of the register files, and leave to run the fetch, or the owner runs it |
| E6 | Charts and the page where the registers disagree: the chart writer, the chart and comparison files, the `build` and `sitecheck` commands, and the site checks a site without entries needs, each with its planted bad page. Local only. Nothing is deployed. | `build --preview`, `build --check` and `sitecheck` exit 0. They exit 0 on the invented good fixture under `tests/fixtures/good/`. On this repository they exit 0 only once step E7 writes the page texts. Those two sentences were added on 2026-11-24, after step E6. | Approval of the chart and comparison files |
| E7 | The fixed page texts for the study, drafted for the owner, and the `email` command, which writes one email with one chart and sends nothing. | `python -m fleetrecord validate` exits 0, and `python -m fleetrecord email` exits 0 for one update. Both exit 0 on the invented good fixture under `tests/fixtures/good/`. On this repository `validate` exits 0, and `email` exits 0 only once `data/updates.toml` holds an update and `pages/email.toml` gives the section `stop`. A build of this repository exits 0 only once `pages/contribution-policy.toml` gives the section `contact`. Those three sentences were added on 2026-11-26, after step E7. | Approval of the page texts |
| E8 | Only if the owner decides to open the site with the chart parts alone: the `export` command and the first public tree, which holds no entry. Going public is by the owner's hand. | `export`, `validate --release`, a release `build` and `sitecheck` exit 0 on the exported tree. | The decision to open this way; the names; the licence; creating the public repository and publishing. The owner decided the first two on 2026-11-28 and the licence on 2026-11-25. The words "the email service" were taken out on 2026-11-28, for step E8: the site opens without the email (open question 13) |
| E9 | The entry checks in the validator: the record format, the statuses, the readings, the change log and the gates, each with its planted bad example. No real entry is written. | `planted` exits 0 for every mechanical check. | Nothing |
| E10 | The fleet records and adjacent records from the first drafts as data files: 13 fleet records and 5 adjacent records, all in the state `draft`. No source is opened in this step unless the owner says so. The step records each reading behind the first drafts as what it was, from a private note its brief names, and records no reading as the owner's. | `validate data` exits 0, and the session's report shows where each hedge, conflict and "not verified" in the drafts went. | Nothing |
| E11 | The methods and the guide sections from the first drafts as data files: 21 methods, all in the state `draft`. | `validate data` exits 0. | The answer on whether the guide needs the readings rule |
| E12 | The attack entries the owner chooses to examine, drafted in the state `draft`. | `validate data` exits 0. | The choice of attacks, and leave to open their sources |
| E13 | The entry pages: the registry index, the pages for fleet records, adjacent records and attack entries, the methods guide, the corrections page and the change-log page, with the remaining site checks and their planted bad pages. Local only. Nothing is deployed. | `build --preview`, `build --check` and `sitecheck` exit 0. | Nothing |
| E14 | The `signoff`, `log` and `pack` commands, and `export` if E8 did not build it. A pre-publication pack for the owner, written to a folder outside the repository: every entry as it would appear, the review-only checks as a list to tick for each entry, the sources nobody has opened, every item whose weakest reading is not yet of a page's own words, each party with the entries that name it, and the questions for the lawyer. | `python -m fleetrecord pack --out <folder>` exits 0 and refuses a folder inside the repository, and the owner has the pack. | Nothing |
| E15 | Readings of the pages' own words: each record read at its first source, and a reading behind each quote, figure, named attribution, confirming or disputing response and core claim. | `validate data` exits 0, and the pack lists no item that still lacks its reading. | Leave to open the sources, and the choice of reader |
| E16 | The gates, applied: the owner's read and sign-off, then the lawyer's view, then the right-of-reply notices and the wait. Advice and replies are applied to the entries. Each change is signed by the owner and logged. | `python -m fleetrecord validate` exits 0 with every changed entry in the change log. | The sign-off of each entry; the lawyer's view; the notices; approval of each change |
| E17 | Going public with the entries, by the owner's hand. If E8 was skipped, this is the first publication: a new public repository whose first commit is the public tree, and the site. If E8 was done, it is one more commit of the public tree. The working repository stays private. | `export`, `validate --release`, a release `build` and `sitecheck` exit 0 on the exported tree. The owner has set the entries to `publishable`. The first commit of the public repository has a message that states the AI involvement. | Setting entries to `publishable`; publishing |
| E18 | Running it, with an update every two weeks. The work is done in the working repository: a fetch, new counts, one email with one chart, sources re-checked, new reports added as `draft` entries, changes logged. Each update reaches the public repository as one more commit of the public tree. Before each update, a reader reads each data register's licence and terms again in full, and the register's file records the readings. That sentence is a correction of 2026-12-03, for the first update. | For each update: `export`, `validate --release`, `build` and `sitecheck` exit 0, every entry shows a last-checked date within that update, and the owner has published it and sent the email. | Each fetch, each publication and each email |
