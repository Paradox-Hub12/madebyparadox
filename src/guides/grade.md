---
title: How to use JustGrade
intro: Open JustGrade in your browser (or install it on Windows), grade a batch of DLI Form 6748a answer sheets from scans or straight from your phone's camera, check anything it wasn't sure about, and export clean scores. Everything runs on your own computer or phone. This guide covers JustGrade 1.3.0 in the browser and 1.2.2 on Windows.
updated: 20 December 2026
---

## Open it in your browser
The quickest way: nothing to install, and it gives the same results as the Windows app.

1. Go to [madebyparadox.com/grade](/grade/) and click `Open JustGrade`. Use Chrome or Edge, on Windows, Mac or Linux.
2. The first time, it loads about 25 MB, which takes a moment. After that it opens quickly, even offline.
3. To keep it handy, install it: click the install icon at the right of the address bar (or the browser menu, then **Install JustGrade**). It then opens in its own window, like any app.

> **Your sheets stay on this computer.** JustGrade reads every sheet here in the browser; nothing is uploaded. It keeps your last batch in this browser so you can come back to it, until you grade the next batch or for 30 days at most. On a shared computer, click `Forget` on the Last session banner when you're done.

## Or install it on Windows
Prefer a Windows app? The **portable version** is the easiest: download [JustGrade.exe](https://github.com/Paradox-Hub12/madebyparadox/releases/download/justgrade-v1.2.2/JustGrade.exe) (116 MB) and double-click it. No Python needed. If Windows warns you, click `More info`, then `Run anyway`.

The **zip version** is smaller but needs Python. About 15–20 minutes, once per PC: you need a Windows 10 or 11 PC, an internet connection for the setup (grading itself works offline), and [JustGRADE.zip](https://github.com/Paradox-Hub12/madebyparadox/releases/download/justgrade-v1.2.2/JustGRADE.zip).

### 1. Install Python
JustGrade runs on Python, a free programming language.

1. Open the Start menu, type `cmd` and press [[Enter]]. In the black Command Prompt window, type `python --version` and press [[Enter]].
2. If you see a version such as `Python 3.12.4`, Python is already there: skip to **2. Unzip JustGrade**. If it says *'python' is not recognized*, carry on.
3. Go to [python.org/downloads](https://www.python.org/downloads/) and click **Download Python**.
4. Open the downloaded file. On the first screen, tick **Add python.exe to PATH**, then click **Install Now**.
5. Close the Command Prompt, open a new one, and run `python --version` again. You should now see a version number.

> **Don't miss the PATH box.** It's the most common mistake, and everything after this depends on it. If you left it unticked, run the installer again and tick it.

### 2. Unzip JustGrade
1. Right-click **JustGRADE.zip** and choose `Extract All…`.
2. Pick a place you'll remember, such as Documents, and click `Extract`.
3. Open the new **JustGRADE** folder. You should see `JustGrade.pyw`, `app.py`, `requirements.txt` and a `static` folder.

### 3. Install the parts it needs
1. In the JustGRADE folder, click the address bar at the top of the window, type `cmd` and press [[Enter]]. A Command Prompt opens in that folder.
2. Type `py -m pip install -r requirements.txt` and press [[Enter]]. Starting with `py` installs everything into the same Python that opens JustGrade.
3. Wait a few minutes. When it ends with *Successfully installed…*, you're done.

> **'py' is not recognized?** Use `python -m pip install -r requirements.txt` instead.

### 4. Open JustGrade
1. Double-click **JustGrade.pyw**. The JustGrade window opens. It's its own window, not a web page.
2. For a proper icon, double-click **Create Desktop Shortcut.bat** once. It puts a JustGrade shortcut on your Desktop that you can pin to the taskbar.

> **"Windows protected your PC"?** JustGrade isn't digitally signed, so Windows may warn you about a downloaded file. Click `More info`, then `Run anyway`.

### Optional: make a JustGrade.exe
To run JustGrade on other PCs without installing Python there:

1. On a PC where JustGrade already works, double-click **build_exe.bat** in the JustGRADE folder.
2. Wait several minutes. When it says *Build finished*, the file is at `dist\JustGrade.exe`.
3. Copy **JustGrade.exe** to any Windows PC and double-click it. A small console window stays open behind it; that's expected.

## Update to a new version
**In the browser**, there's nothing to do: JustGrade updates itself the next time you open it online.

**Zip version on Windows:**

1. Export any results you still need. JustGrade keeps its last session inside its own folder, so it goes when the folder goes.
2. Close JustGrade.
3. Delete the old JustGRADE folder. Don't unzip the new one on top of it.
4. Unzip the new version in its place, then run `py -m pip install -r requirements.txt` in the new folder. It only installs what's new.
5. Open JustGrade. If you use the desktop shortcut, run **Create Desktop Shortcut.bat** again.

The version number is at the bottom of the JustGrade window.

## Quick start
JustGrade reads the bubbles on each scanned sheet, scores it against your answer key, matches each student ID to a name from your roster, and flags anything it wasn't sure about. A batch of 150–200 sheets is graded in one go.

1. Open JustGrade, choose the quiz type (**ALCPT** or **Book Quiz**) and, if you like, type a test name.
2. Drop in the **answer key** PDF, the **student sheet** PDFs and your **roster** (.xlsx). Added the wrong file? Click the **×** next to its name.
3. Click `Grade batch`. A progress bar counts the sheets.
4. Read any red key warning, then click `View answer key reading` and check the key was read correctly.
5. Work through the [review checklist](#review-checklist).
6. Click `Export Excel` to save the scores.

> **Picking up where you left off?** When JustGrade opens, a **Last session** banner shows your most recent batch. Click `Restore` to bring it back with all your corrections.

## Quiz types
Pick the quiz type first. It fills in sensible defaults, and every field stays editable.

- **ALCPT** (default): 100 questions. Listening Q1–66, Reading Q67–100. Final score: the number correct, out of 100.
- **Book Quiz**: 50 questions. Listening Q1–25, Reading Q26–50. Final score: correct × 2, out of 100.

Book Quiz also splits its questions into **Vocabulary**, **Grammar**, **Skill** and **Function**. Type each one's question numbers with ranges, such as `1-10,15` or `11-14,16-20`. Leave a box empty to skip it. Category scores then show up everywhere: the summary cards, the Students tab, Question Difficulty and both exports.

Only questions up to the last Reading question are scored. Anything marked after it is ignored.

![Book Quiz settings](img/book-quiz.webp "Book Quiz selected, with the Listening/Reading split and the four category boxes.")

## Grading a batch
Everything happens on one screen.

1. **Answer key**: one PDF of a correctly filled-in sheet.
2. **Blank template** (optional): a blank sheet helps JustGrade find the bubble grid. Without it, the key page is used.
3. **Student sheets**: one or more PDFs, as many pages as you like. Each file shows with an **×** to take it out; `Remove all` clears the list.
4. **Roster** (optional): an .xlsx with a Student ID column and a Name column. See [Roster format](#roster-format).
5. **Quiz type and section split**: change them only if this test differs from the default.
6. **Test name** (optional), such as "Class 12". It goes on the Excel title row and into the export file names.
7. Click `Grade batch`.

![The Upload and grade screen](img/upload.webp "The Upload & grade screen, with the Last session banner and an × on every file.")

**Double-check methods** (optional) never change a score. They only add a flag when something disagrees:

- **Local search for slightly-off marks** (recommended): rechecks each bubble in a small area around where it should be, which catches faint or partial marks. Grading takes about twice as long.
- **Alignment cross-check (Q101–120)**: these questions are always blank on this form, so they're a free check that each page lined up. It turns itself off, and says so, if they aren't blank in your batch.

If you add the same PDF twice, the copy is skipped. Two different files with the same name are both graded; the second shows as, for example, "scan (2).pdf".

![Progress bar](img/progress.webp "The progress bar while grading.")

## Grade with your phone's camera
No scanner? In the browser version, JustGrade can read the sheets from photos: the answer key first, then one photo per student sheet. It works on a phone or tablet (open [madebyparadox.com/grade](/grade/) and tap `Open JustGrade`), and on a computer with photos you've already taken. The Windows app reads scans only.

1. Set the **quiz type**, **section split**, **test name** and **roster** as usual.
2. Tap `📷 Use camera` at the top of the Upload & grade panel.
3. Tap `Photo of the answer key` and photograph the filled-in key. JustGrade reads it and says how many questions have one answer. A blank or doubled key answer is named, so you can fix the key and photograph it again.
4. Tap `Photo of the next sheet` for each student sheet. Each one is read in a couple of seconds and added to the list with its ID and score. `Choose photos…` adds several photos you've already taken; `Remove` takes a sheet out.
5. Tap `Done: show results`. You get the usual results: summary cards, the Students tab, the sheet window, exports and Restore.

![Camera mode on a phone](img/camera.webp "Camera mode on a phone: the key is read, and three sheets are in the list with their scores. IDs are blurred here.")

**For a photo that reads first time:**

- Lay the sheet flat on a dark or plain surface, in good light, with no shadow from your hand or phone across it.
- Get the whole sheet in, including the black marks along the top and left edge. A sheet turned or held sideways is fine.
- Fill most of the picture with the sheet, and hold the phone still so the photo is sharp.

**When JustGrade asks for a retake**, it couldn't read that photo safely, so nothing was added. The message says why: it couldn't find the black marks, the sheet is too small in the photo, the photo is blurred, or part of the sheet couldn't be lined up (a shadow, a fold or an edge cut off). Take that sheet again.

**Shiny pencil.** Pencil can catch the light and look pale grey in a photo. JustGrade looks again at those answers by colour, reads them, and tags the sheet **check scan** with the question numbers, so you can check them in the sheet window.

In testing, every answer and every student ID on real phone photos was read correctly, including photos at a steep angle, turned sideways, with an edge cut off or with a keyboard in the shot. As with scans, open any sheet with a flag or a **check scan** tag before you export.

## Reading your results
**Check the key first.** If a red banner appears above the summary cards, the key has a question with no answer or two answers. That question is left out of every score; if it's a mistake, fix the key sheet and grade again. Then click `View answer key reading` to see every key answer circled. If the key was misread, every score is wrong.

![Key warning](img/key-warning.webp "The key warning, shown only when the key needs attention.")

The summary cards show the sheets graded, the class average, each section and category, sheets with blanks or double marks, unmatched IDs, absentees, sheets with scan warnings, and any sheets that couldn't be read.

![Summary cards](img/results-cards.webp "Summary cards and the export buttons. Corrections saved, on the right, means your changes are stored.")

### Scans that weren't perfect
JustGrade reads sheets that are a little off. A sheet scanned **upside down** is turned round, a sheet **tilted** up to about 5° is straightened, and a scan that's **too pale** is brightened. It also warns you when a scan looks **dark** or **blurry**, because light marks can be misread there.

On every sheet, JustGrade also lines up each block of questions with the bubbles printed on that page, so a small second mark (a ringed letter plus a dot in another bubble, say) is still caught even when the answer key came from a different scan.

Each of these sheets gets a **check scan** tag. Open it to see what happened. A page is only read when all its alignment marks line up, so a page that still can't be lined up is listed as unreadable rather than read wrong.

## The Students tab
One row per sheet: ID, name from the roster, section and category scores, final score, flags and the double-check result. Click any column header to sort.

- **Search** by name or ID as you type.
- **Flagged only**: sheets with a blank or double-marked question.
- **Unmatched ID only**: IDs that aren't on the roster.
- **Double-check disagreements only**: sheets where the second reading found something different.
- **Duplicate IDs only**: sheets that share an ID with another sheet.

![The Students tab](img/students-table.webp "Tags appear right in the table. Student names and IDs are blurred in every screenshot in this guide.")

### What the tags mean
- **clean**: no blank or double-marked questions. Nothing to do.
- **a number**, such as 2: that many questions were blank or had two bubbles. Open `View` and decide each one.
- **check scan**: the sheet was turned, straightened or brightened, or the scan looks dark or blurry. Open `View` and check the circled answers.
- **agrees**: the second reading matched the first.
- **1 disagree**: the second reading found a different answer. Open `View` and decide which is right.
- **aligned (±Npx)**: the page lined up correctly.
- **duplicate ID**: another sheet has the same ID. Open both and fix the misread one.
- **unmatched**: the ID isn't on the roster. Check the ID bubbles and correct it in `View`.
- **check ID**: one ID digit had two bubbles; the sheet was matched to the only student whose ID fits. Confirm it's the right student.
- **1 edited**: you changed an answer or the ID. Just a reminder.
- **?????**: the ID bubbles couldn't be read. Type the ID in `View`.

## Correcting a sheet
Click `View` on any row to see the scanned sheet with every mark circled: green if it matches the key, red if not.

![The sheet window](img/view-window.webp "The sheet window for a tilted sheet: the Check this scan note, every mark circled, and a blank question in amber.")

**Choose what to review.** Untick `Correct`, `Incorrect` or `Flags` to hide that group. With only Flags ticked, you see just the questions that need a decision: blanks, double marks, and any question the double-check disagrees with, even if it was read as correct or incorrect. Those rows are bold.

**Colours.** Correct rows are green, incorrect red, blank amber and multiple purple. Blank and multiple rows are shaded and bold.

![The four row colours](img/review-colours.webp "Correct, incorrect, blank and multiple.")

**Override an answer.** Pick the letter the student actually marked, or blank, from the dropdown. The sheet's scores, the class averages and Question Difficulty all update at once. `reset` undoes it.

**Fix a Student ID.** Type the right ID and click `Save`. The sheet is matched to the roster again. `reset` brings back the ID that was read.

> **Corrections save themselves** a moment after each change. If you close JustGrade, click `Restore` on the Last session banner next time. Grading a new batch asks first, because it replaces the current results.

## Other tabs
**Absentees** lists everyone on the roster with no matching sheet.

**Question Difficulty** shows each question's % correct and its correct, incorrect, blank and multiple counts. Click `% correct` to put the hardest first: a question most of the class missed may need reteaching, or the key may be wrong.

![Question Difficulty](img/question-difficulty.webp "Question Difficulty, hardest questions first.")

**ALCPT Score Manager** is built in as its own tab. Click `Send current results to ALCPT tab` to load each ID, name and final score.

## Review checklist
Run these in order on every batch before you export.

1. **Answer key**: click `View answer key reading` and confirm every key answer. Deal with any red key warning first.
2. **Unreadable sheets and scan warnings**: rescan pages that failed to read, and check each **check scan** sheet.
3. **Duplicate IDs only**: open each pair and fix the misread ID.
4. **Unmatched ID only**: correct each ID, or confirm the student isn't on the roster.
5. **Flagged only**: decide every blank or double mark.
6. **Double-check disagreements only**: check each one on the scan.
7. **Absentees**: confirm everyone listed really missed the test. A name here can also mean a sheet with a wrong ID.

## Exporting
Every export includes your corrections.

- `Export Excel`: a colour-coded .xlsx with a title row (quiz type, test name, date), then ID, name, final score out of 100, and each section and category. Sheets that couldn't be read are listed at the bottom.
- `Export CSV`: one row per student with the scores and every question's marked answer. Opens cleanly in Excel.
- `Print / Save as colorful PDF`: a printable report of the cards and results. Choose "Save as PDF" in the print window.
- **Question Difficulty** has its own CSV export.

Files are named after the quiz type, test name and date, such as `ALCPT_Class-12_2026-11-30.xlsx`.

## Roster format
An .xlsx file with at least two columns. Headers are found automatically:

- **Student ID**: `Student ID`, `SCN`, `ID` or `Cadet ID`
- **Name**: `Name`, `Student Name`, `Cadet Name` or `Full Name`

The JustGRADE folder includes `sample_roster_format.xlsx` as a working example.

## Something went wrong?
- **The browser version says it couldn't load, or nothing happens when you click `Grade batch`.** Use an up-to-date Chrome or Edge, and make sure you're online the first time you open it.
- **The browser tab closes or stops partway through a very large batch.** Close other tabs and grade again, or grade the batch in two parts. The Windows app handles any size.
- **'python' is not recognized.** Python isn't installed, or **Add python.exe to PATH** wasn't ticked. Run the Python installer again and tick it.
- **'py' is not recognized.** Use `python -m pip install -r requirements.txt`.
- **"Some add-ons JustGrade needs aren't installed".** Choose `Yes`. A window installs them; when it says Done, open JustGrade again. This happens when a PC has two copies of Python.
- **"Reading the roster needs the add-ons…" or Excel export fails.** The same missing add-ons. Close JustGrade, open it again and choose `Yes`, or run `py -m pip install pandas openpyxl`. Export CSV works in the meantime.
- **JustGrade.pyw does nothing.** Double-click **JustGrade (debug console).bat** instead. It opens the same app with a window behind it that shows any error. Send us a screenshot of it.
- **A fix or new version isn't showing.** An old copy is still open or in use. Close JustGrade, delete the old folder, unzip the new one and open it again.
- **A photo keeps asking for a retake.** Lay the sheet flat in good light, get the whole sheet and its black marks in the picture, move closer so the sheet fills it, and hold still. If one photo still won't read, scan that sheet instead.
- **"registration mark mismatch" or "page alignment does not fit".** That page is cropped, folded, sideways, tilted more than about 5°, or very dark. Rescan it flat and straight, then grade again.
- **A red key warning.** A bubble was missed or doubled on the key. Fix the key and grade again, or accept that those questions are left out.
- **"alignment check: disabled".** Questions 101–120 weren't blank on most sheets. Scores are fine; only the extra check is skipped.
- **A student shows as absent but took the test.** Their ID was misread. Find the sheet under **Unmatched ID only** and correct it.
- **Your corrections are gone.** Click `Restore` on the Last session banner. Only the most recent batch can be restored, and batches older than 30 days are cleared.

Still stuck? Email [hello@madebyparadox.com](mailto:hello@madebyparadox.com?subject=JustGrade%20help) with a screenshot, or open **About JustGrade** at the bottom of the app: it has QR codes for this page and for our WhatsApp chat.

## Privacy
JustGrade runs on your own computer, in the browser or as a Windows app. Answer sheets, photos, rosters and scores never leave it (photos are read on the phone or computer that took them): nothing is uploaded, and there's no account. The browser version keeps your last batch (results, corrections and sheet images) in this browser's own storage, so you can restore it; grading a new batch replaces it, it's cleared after 30 days, and `Forget` deletes it at once. The Windows app keeps it in its own folder.
