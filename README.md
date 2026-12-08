# AI's part in security incidents

A study of AI's part in security incidents over time: charts of counts from public registers, pages on claimed AI-agent attacks, and a registry of fleet sightings.

The project changed on 2026-11-22. Since that date it is a study of AI's part in security incidents over time, for people who defend systems and for students of security. Before that date it was a record of fleet sightings alone. It will publish charts of counts taken from public registers, each register credited under its own licence; a page for each claimed AI-agent attack it examines; a registry of fleet sightings; a page that shows where the registers disagree; a methods guide labelled as untested; a corrections page, a change log and the data as a download; and an email every two weeks with one chart. The name and the line above come from the project template. The line was changed on 2026-11-22 to describe the study. The name was changed on 2026-11-28, when the owner chose it.

In the registry, a sighting is a publicly reported case of AI agents acting on the open internet in a way their operator had not announced. The registry follows each fleet over time under one ID, puts a status on every claim, keeps what a source claims apart from what its evidence shows, and logs every correction in public with its date. It is not real-time, it is not security advice, and it makes no attribution of its own. It sells nothing.

Until 2026-11-28 the study had a working name, "Agent Fleet Record", chosen when the registry was the whole project. On 2026-11-28 the owner chose its name, "AI's part in security incidents", and the name of its public repository, `ai-security-incidents`.

## Where this stands

Nothing is published yet. There is no site, and this repository holds no entries. It holds a spec, the rules for the sessions that build the study, tests of the structure of both, the first code and the first data. The code is the validator's frame, the fetch command, the build and the site check, the email command, and the export command. The data is under `data/`: the record file, a file for each of the six registers the owner chose, the fetch log and the counts of the first fetch of the three registers used for data, on 2026-11-23, a chart of each of those three, and one comparison. The page texts are under `pages/`. Step E7 drafted them, and the owner approved them with its merge on 2026-11-26.

- `SPEC.md` says what is being built and what done looks like. An AI session (Claude) drafted it on 2026-11-14. The owner approved it the same day with four changes, which are written in. A second revision of 2026-11-22 widens it into the study; an AI session (Claude) wrote that revision, and the owner approved it the same day. One section of it, on contributions, is a proposal the owner has not approved, and is marked as one. Most of its open questions are still open. Step E2 found faults in the spec. An AI session (Claude) drafted corrections on 2026-11-22, and each is marked in the spec with the words "after step E2". The owner approved them on 2026-11-23, with the merge that brought them to the main branch. An AI session (Claude) drafted one more correction on 2026-11-23, marked in the spec with the words "after step E3": the fetch goes on when a host answers that it has no robots file. Corrections after steps E4 and E5 followed the same day. The owner approved each of the three on 2026-11-23, with the merge that brought it to the main branch. An AI session (Claude) drafted a correction after step E6 on 2026-11-24, marked in the spec with the words "after step E6". The owner approved it on 2026-11-25, with the merge that brought it to the main branch. The owner decided six more of the open questions on 2026-11-25, before step E7, and an AI session (Claude) wrote the decisions into the spec. The owner approved them on 2026-11-26, with the merge of step E7. An AI session (Claude) drafted a correction after step E7 on 2026-11-26, marked in the spec with the words "after step E7". That correction is a draft. It reaches the main branch only by a merge that the owner approves.
- `CLAUDE.md` holds the rules for builder sessions and the approval gates.
- The owner decided three of the spec's open questions on 2026-11-23, by taking the spec's own recommendation for each: counts are by calendar month, only counts are kept and no copy, and the fetch is started by hand on the owner's own machine.
- `fleetrecord/` is the Python package that the spec names. Step E2 of the spec's build order built its first part on 2026-11-22: the validator's frame. Step E3 built the second on 2026-11-23: the fetch command, the count files and the fetch log, with their checks. An AI session (Claude) wrote both. Step E6 built the third on 2026-11-23: the chart writer, the `build` and `sitecheck` commands, and the checks on the chart files and the comparison files. An AI session (Claude) wrote it. Step E7 built the fourth on 2026-11-25: the `email` command, and the checks on the page texts and on the list of updates. An AI session (Claude) wrote it. Step E8 built the fifth on 2026-11-28: the `export` command, and the workflow that the public tree carries. An AI session (Claude) wrote it. Step T3 of the timeline's build order built the sixth on 2026-12-05: the formats of a timeline event and of a wave in the validator, and five of the timeline's checks. An AI session (Claude) wrote it. Step T5 built the seventh on 2026-12-07: the file of copied fields that the fetch writes beside a count file, the second part of TL-08, and the key of a register in each source of role `register`. It was tested against local stand-ins only, and fetched nothing. An AI session (Claude) wrote it. The spec's build order has 18 steps.
- `tests/fixtures/good/` holds a small invented record that passes every check built so far: a record file, two invented registers, a count file for each, and a fetch log. Step E6 added a third invented register, which asked to be left out, two charts, a comparison, and four invented page texts that the build reads. Step E7 added the invented update that the spec gives and the email's invented fixed words. It gave the about page every section the spec asks for, and the contribution policy a section `contact`, each with invented words. For the quiet launch, the section `contact` got an invented email address, on a host kept for examples. Step T3 added ten invented events and one invented wave, set in 2031, with the IDs that the spec keeps for examples: `EV-0000` to `EV-0009`, and `W-000`. Step T5 added a second invented wave, `W-001`, so that one event is in two waves. It gave each source of role `register` its register's key. The fixture holds no file of copied fields, and no register's file in it has a `copied` table.
- `tests/planted/` holds sixty planted bad examples. Each is a copy of the good fixture with one thing broken.
- `tests/planted-pages/` holds ten planted bad pages. Each is the preview build of the good fixture with one thing broken.

What the validator does:

- It has two commands, `validate` and `planted`. They are described under "Running the checks" below.
- It has nineteen of the spec's mechanical checks. Seven are the checks the spec marks "Required in E2": CK-07, CK-10, CK-11, CK-27, CK-28, CK-39 and CK-40. Five are the checks it marks "Required in E3": CK-42, CK-43, CK-45, CK-47 and CK-48. Four are the checks it marks "Required in E6": CK-51, CK-52, CK-53 and CK-55. Three are the checks it marks "Required in E7": CK-16, CK-21 and CK-56. CK-52 holds only for a release, and runs only with `--release`. The spec lists 24 more mechanical checks. None of those is built.
- Since step T3 it also has five of the mechanical checks that the spec's section "The timeline" lists apart: TL-01, TL-02, TL-03, TL-05 and TL-08. Step T5 built the second part of TL-08 on 2026-12-07, on the files of copied fields and on a register's `copied` table. Step T5 also made TL-05 refuse a `responds_to` quote of more than 15 words. The section lists three site checks, which step T6 builds. One of them is TL-09, which the section listed as a mechanical check that is not a site check until the owner's answers of 2026-12-05.
- Step E7 also built the part of CK-11 that the page texts need. A paragraph of a file under `pages/` may hold a link, written `[words](address)`, and the address inside it is not refused. An address outside a link is refused, and so is a link in a file under `data/`.
- Step E3 built a sixth check, CK-44, which refused two fetches of one register less than 24 hours apart. The owner removed that limit on 2026-11-23. An AI session (Claude) drafted the correction that withdraws the check, marked in the spec with the words "after step E5". The owner approved it on 2026-11-23, with the merge that brought it to the main branch.
- It knows eleven kinds of file: the record file, `data/record.toml`; a register's file, `data/registers/<key>.toml`, which since the correction after step E6 may give a `note`; a count file, `data/counts/<register>/<date>.toml`; the fetch log, `data/fetches.toml`; since step E6, a chart file, `data/charts/<key>.toml`, a comparison file, `data/comparisons/<key>.toml`, and a fixed page text, `pages/<name>.toml`; since step E7, the list of updates, `data/updates.toml`; since step T3, a timeline event, `data/events/EV-nnnn.toml`, and a wave, `data/waves/W-nnn.toml`; and, since step T5, a file of copied fields, `data/counts/<register>/<date>.copied.toml`. A register's file may give a `copied` table since step T5. It refuses a file of any other kind, because it cannot check one yet. This repository's `data/` holds no event, no wave and no file of copied fields.
- For one check, CK-48, it also reads the package's own modules under `fleetrecord/`, as text. It refuses a module, other than the fetch command, that imports a module that opens network connections.

What the fetch command does. `python -m fleetrecord fetch <register>` fetches one register once and writes its dated counts. It is the only part of the project that touches the network, and `fleetrecord/fetch.py` is the only module that can. It is described under "The fetch command" below. Do not run it unless your step says to.

What is not built yet. The validator has no check for an entry. The `signoff`, `log` and `pack` commands do not exist. The build makes the pages that a site without entries needs, and not yet the pages of entries. It makes no page of the timeline yet.

The owner is the GitHub user `11thNomad`. The code is licensed Apache-2.0 (see `LICENSE`). On 2026-11-25 the owner decided that the study's own words are under CC BY 4.0, and that each chart and table says its counts stay under their register's licence. That decision reached the main branch with the merge of step E7, which the owner approved on 2026-11-26. The correction after step E7 also writes it into `CLAUDE.md`, under "Owner decisions".

## AI involvement

AI agents help build this project and will help compile the record. `SPEC.md`, the additions to `CLAUDE.md`, this README, the code and the tests were drafted with AI assistance (Claude). The plan is that AI sessions read published sources and draft entries, that every entry says how each of its sources was read and by whom, and that the owner reviews and signs off every entry before it is published. No entry exists yet, so none has been reviewed.

No model takes part in a check. The validator is plain code.

This project was started from the Copier template `agent-project-template`. Copier keeps the answers it was given in `.copier-answers.yml`, so do not edit that file by hand. Step E8 changed one answer by hand, `project_name`, to the name the owner chose, on the orchestrator session's instruction. No session runs the template.

## Running the checks

Python 3.11 or later is needed, because the code reads TOML with `tomllib`. The code has been run on Python 3.13.1 on Windows 11 and on nothing else. The package uses the standard library only. The one installed package is pytest, for the tests.

Set up once, from the repository's folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

On macOS and Linux, use `.venv/bin/python` in place of `.venv\Scripts\python`.

Then there are three commands. Each one passes when it exits 0.

```
.venv\Scripts\python -m pytest
.venv\Scripts\python -m fleetrecord validate
.venv\Scripts\python -m fleetrecord planted
```

**`python -m pytest`** runs the test suite. It makes no model calls. It runs with the network blocked: `tests/conftest.py` replaces the calls through which Python opens a connection, and a test that tries one fails. A process that the tests start is blocked in the same way.

**`python -m fleetrecord validate`** checks every file under `data/` and `pages/`. It prints one line for each refusal: the check's ID, the file, the field and a message. In a field's name, list items are counted from 1, so `readings[2].by` is the reader of the second reading. It exits 0 only when nothing is refused. A count of files and refusals goes to the error stream.

- `validate data` and `validate pages` check one folder alone.
- `--root <folder>` works on another folder that is laid out like the repository.
- This repository's `data/` folder holds the files of steps E4, E5 and E6, and the command checks them. It checks the page texts under `pages/` as well, which step E7 drafted. To see the command check an invented record, give it the good fixture: `.venv\Scripts\python -m fleetrecord validate --root tests/fixtures/good`.
- With `data` or `pages` named, the modules are not checked.
- A refusal never repeats the address or the credential-shaped string it refuses. It names the file and the field.

**`python -m fleetrecord planted`** runs the validator on each folder under `tests/planted/`. It exits 0 only when every check built so far has an example, every example is refused, and each is refused by the check it was planted for and by no other. An example's folder is named for its check, such as `CK-07-ipv4`. Exit 0 today covers the nineteen checks of steps E2, E3, E6 and E7 that stand, and the five checks of step T3. Step T5 planted eleven more examples for the parts it built, and built no new check. An example for CK-52, which holds only for a release, is validated as a release. It says nothing of the checks that are not built.

One planted example alone makes `validate` exit 1, with one line:

```
.venv\Scripts\python -m fleetrecord validate --root tests/planted/CK-07-ipv4
```

## The fetch command

```
.venv\Scripts\python -m fleetrecord fetch <register>
```

This is the only command that touches the network. A builder session runs it only when its step says to. Step E5 said so: on 2026-11-23 it fetched each of the three registers used for data once. The fetch log, `data/fetches.toml`, lists every fetch the command has made: those three, one more of each register for the update of 2026-12-03, and any later one. Apart from the fetches the fetch log lists, the command has been run against local stand-ins in the tests and against nothing else.

`<register>` is the key of a register, which names its file under `data/registers/`. In this order, the command:

1. refuses unless the register's `use` is `data`, its licence is marked open, its licence and its terms are each read in full, and `fetch_allowed` is `true`;
2. no longer does anything. Until the correction after step E5 it refused a fetch less than 24 hours after the last fetch of that register. The step keeps its number, as in the spec;
3. asks for the robots file of each host the register's data is on, and stops if one cannot be read, or does not allow the fetch. It does not stop for a host that has no robots file;
4. fetches the register's one data address, once;
5. counts by the register's series and by calendar month, and writes `data/counts/<register>/<date>.toml`. Since step T5, where the register's file gives a `copied` table, it also writes `<date>.copied.toml` beside it: the fields of each record that the table names, and no other. It writes both files or neither;
6. appends one line to `data/fetches.toml`.

A second fetch of the same register on the same day writes `<date>-2.toml`, a third `<date>-3.toml`, and so on. The command never writes over a count file. A chart is drawn from the latest count file: the latest date, and on that day the highest number.

It exits 0 only when a count file was written. It keeps no copy of what it fetched: only the copy's size and its SHA-256, and, since step T5, the fields that a register's `copied` table names. No register's file in this repository has that table.

What it will not do:

- It opens `https` addresses only. It cannot read a file on this machine, whatever a register's file says.
- It follows no redirect, uses no proxy, and does not try again.
- It sends one user agent, the `fetch_agent` that `data/record.toml` gives. It refuses to run without one. The owner chose the user agent, with its contact, on 2026-11-23.
- It goes on without a robots file in one case only: the host's server answers the request for that file with status 404 or 410, which says the host has none. The line in the fetch log then names the host under `robots_absent`. It stops for every other answer that does not return the file: any other status from 400 to 599, a redirect, an empty answer, or no answer. That is narrower than RFC 9309, and the spec asks for it.
- It refuses a register with more than one data address. The spec does not say what the copy's size and hash are then.
- It counts nothing if it cannot read the date of an item it should count. A count that left items out would still look like the register's count.

Once the command has asked a server for anything, it writes a line in the fetch log, whatever happened next. So the log shows every run that asked a server for anything.

How it reads a robots file. It reads each one twice. The first reading is Python's own parser. That parser does not read every robots file as RFC 9309 means it, and alone it can allow a fetch that the file forbids. The second reading, in `fleetrecord/robots.py`, follows the RFC's own rules for groups and for matching. The command fetches an address only when both readings allow it, so the second reading can only make it stop more often. Tests in `tests/test_fetch.py` show each case found where the two readings disagree, and the command stops in each. Three of those tests were once named `open_gap`, and are now named `closed_gap`. An AI session (Claude) wrote the second reading on 2026-11-23, in a correction after step E4. The owner approved that correction on 2026-11-23, with the merge that brought it to the main branch.

## The build and the site check

```
.venv\Scripts\python -m fleetrecord build --preview --check --out <folder>
.venv\Scripts\python -m fleetrecord sitecheck <folder>
```

**`build`** writes the site from `data/` and `pages/` alone, into an empty folder outside them. It opens no connection and reads no clock. It runs the validator first, with `--release` for a release build, and writes nothing if the validator refuses anything. `--preview` puts the preview banner on every page. `--check` builds a second time and exits 1 if any byte differs. The pages are written from Python with the standard library, with every text from a file escaped. No template package is installed. The spec says so since the correction after step E6.

It writes the home page, the charts, a page for each chart, the page where the registers disagree, the registers, the data download, the about page, the page on how to report or correct, and the updates page. Each chart is a still SVG image with no script, no animation, no link and no outside reference. Since the design step of 2026-12-01, each chart is drawn four times: wide and small, in a light look and a dark one. A page shows the small image on a narrow screen and the dark one when the reader's system asks for a dark scheme. Each page's head gives a description and the tags a site reads for a preview card, and links a small tab icon, `icon.svg`. The style stands in each page's head. The pages of the entries come in step E13.

Where a register's file gives a `note`, every page that names the register shows the note beside the register's name, and the data download carries it as a field of the register's file. A chart's image does not carry it. The correction after step E6 added the note.

Since the quiet launch of 2026-11-29, the line "Counted by month by this study from the register's data." stands after the register's credit beside each chart and each table of counts, and in each image. Since 2026-12-01 the data page carries it too, after the licence of each register used for data.

Where a page needs a fixed page text that is not there, the build still writes every page. It puts a line naming each missing text in its place, and exits 1. To see a build pass, give it the good fixture: `--root tests/fixtures/good`.

**`sitecheck`** runs the nine site checks that the spec marks for step E6 on a built folder, beside the files under the root it was built from. It prints one line for each refusal, and exits 0 only when there is none. Each check has a planted bad page under `tests/planted-pages/`.

## The email command

```
.venv\Scripts\python -m fleetrecord email <n> --out <folder>
```

**`email`** writes the email of update `<n>` of `data/updates.toml` into an empty folder outside the repository. It sends nothing, opens no connection and reads no clock. It runs the validator first, and writes nothing if the validator refuses anything.

It writes one file, `email-<n>.eml`, in the form of an email. Its text holds what the spec lists, in order: the study's name, the opening line, the chart's title, the chart's note where the chart's file gives one, a plain table of the chart's numbers, the register's credit as the pages give it, with the register's note where its file gives one, the line that this study counted the register's data by month, and the sentence that the counts stay under the register's own licence, the register's address, the date of the data, three standing lines, the addresses of the chart's page and of the corrections page, and how to stop receiving it. The standing lines say that the study is not real-time, that it is not security advice, and that AI agents help compile it. The correction after step E7 added the chart's note and the line on AI help. The quiet launch of 2026-11-29 added the line that this study counted the register's data by month. The pages and the chart's image carry it too. The chart's SVG image is attached. It is the wide image in the light look, as the build draws it. The owner chose that form on 2026-11-25. The fixed words come from `pages/email.toml`. Where one is missing, the email names it in its place, and the command exits 1.

Since step E8 the record file gives the site's address as `site_url`, and the email gives each page's full address under it. A record file without `site_url`, such as the good fixture's, gives each page as its path on the site. This repository has no `data/updates.toml`, because which update comes first is the owner's choice. To see the command write an email, give it the good fixture: `--root tests/fixtures/good`.

## The export command and publishing

```
.venv\Scripts\python -m fleetrecord export --out <folder>
```

**`export`** writes the public tree into an empty folder outside the repository. The tree is every file git tracks for the repository, as it stands in the working tree. An entry or guide section in the state `draft` is written as a stub: its ID or key, its kind and its state, and nothing of its text. The command publishes nothing, opens no connection and reads no clock. It exits 0 only when the tree passes `validate` and holds no text of a draft. It asks git which files are tracked, so it needs git, and its root must be the repository's own top folder.

A change that is not committed goes into the tree, so export from a clean working tree. This repository has no entry yet, so its tree holds no stub. Until step E9 the validator has no format for an entry. So a tree that holds the stub of an entry does not pass `validate`, and `export` exits 1 for it.

### What the workflow runs

The tree carries one GitHub Actions workflow, `.github/workflows/pages.yml`. It runs only in the public repository, on each push to `main`. It sets up Python 3.13 and runs these three commands:

```
python -m fleetrecord validate --release
python -m fleetrecord build --out _site
python -m fleetrecord sitecheck _site
```

Then it deploys the folder `_site` to GitHub Pages. It installs no package and fetches no register. If a command exits non-zero, nothing is deployed. Each action it uses is pinned to a full commit. The job that runs the study's code may only read the repository. The job that deploys holds the two permissions a Pages deployment needs, `pages: write` and `id-token: write`, and runs none of the study's code.

A release build exits 1 while a page lacks a fixed page text. Until 2026-12-01 the section `contact` of `pages/contribution-policy.toml` was missing, so the workflow would have deployed nothing. Since then the section names the public repository's issues on GitHub, until the study's own email address exists, and a release build of this repository exits 0.

### Publishing the public tree

Publishing is the owner's act. No session publishes, pushes or creates an account. These are the owner's steps for the first publication, in order.

1. In this repository, with nothing left to commit, write the public tree into a new folder outside the repository. The command must exit 0.

   ```
   .venv\Scripts\python -m fleetrecord export --out <folder>
   ```

2. On GitHub, under the handle `11thNomad`, create a new public repository named `ai-security-incidents`. Add no README, licence or other file to it, so that it starts empty.
3. In the exported folder, start a git repository whose branch is `main`:

   ```
   git init -b main
   ```

4. Make the handle the author of its commits, for this repository only, so give no `--global`. Use the handle's GitHub no-reply address. GitHub writes it as `<id>+11thNomad@users.noreply.github.com`. The owner finds the id in their GitHub email settings, and puts it in place of `<id>`.

   ```
   git config user.name "11thNomad"
   git config user.email "<id>+11thNomad@users.noreply.github.com"
   ```

5. Make the first commit. Its message states the AI involvement, as `SPEC.md` asks under "Other fixed constraints": AI sessions drafted the files, and the owner reviewed them.

   ```
   git add --all
   git commit -m "The public tree of the study, first published. AI sessions (Claude) drafted the files, and the owner reviewed them."
   ```

6. Push it to the new repository:

   ```
   git remote add origin https://github.com/11thNomad/ai-security-incidents.git
   git push -u origin main
   ```

7. On GitHub, in the repository's settings, under Pages, turn on GitHub Pages with GitHub Actions as its source. If the run that the push started failed because Pages was not on yet, run it again from the repository's Actions tab.

The site is then at the address that `data/record.toml` gives as `site_url`.

## Tests

The tests check six things.

The first is the structure of `SPEC.md`, `CLAUDE.md` and this README: that every section is present, that every publishing rule has a named check, that every mechanical check asks for a planted bad example, that the proposed section is marked as proposed, that the worked examples parse, are labelled as invented and follow the rules they illustrate, that the format says how each source was read, and that the spec holds no IP address and names none of the parties in the record's first drafts.

The second is the validator. The tests break the good fixture one thing at a time and look at what is refused. They check that each fault gives one refusal, from the one check that owns it. They check that the checks built are the ones the spec marks for the steps done, that each planted example differs from the good fixture in one field of one file, and that every fixture is labelled as invented, is set in 2031 and uses only addresses reserved for examples.

The third is the block on the network: that each way out is refused, that a test which opens a connection fails, and that no module but the fetch command loads a module that opens connections.

The fourth is the fetch command. The tests hand it a stand-in for the network as a Python argument, and the stand-in answers from memory. The command line has no option for that, and no data file can name it. The tests cover each way a fetch is refused, stops or fails, and what is written each time. They also show what Python's standard library does by itself with a missing robots file and with a redirect, which the command does not rely on.

The fifth is the build, the site check and the email. The tests build the good fixture, show that the same files give the same bytes, and break the built pages one thing at a time. Each site check refuses its planted bad page and no other check does. They write the email of the good fixture's invented update and read it back, and hold its whole text to what the spec lists.

The sixth is the public tree, which step E8 added. The tests make invented roots into git repositories of their own and export them. They hold the tree to every tracked file, byte for byte, and each draft to a stub with nothing of its text. They export this repository and scan its tree for a path into a user's folder, for the names and addresses git holds, and for any email address. One address may stand in the section `contact` of `pages/contribution-policy.toml`, and nowhere else: the study's own, when the owner gives it. That section is still missing here, so the tests try the rule on the good fixture's invented address. They hold the workflow's pins, its permissions and its commands, and the owner's steps to publish.

The tests run with the network blocked and make no model calls.
