"""Builds the live madebyparadox.com pages: home, Products, Services, one page per app/service, About, Contact,
Privacy Policy, Terms of Use, Disclaimer & Copyright, Site map, 404, assets/site.css + site.js, sitemap.xml, robots.txt.
Run from anywhere:  python3 src/site/build.py
Content (names, taglines, features, prices) lives in APPS / SERVICES below. Edit here, never in the HTML."""
import os, html, re
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]          # repo root
OUT = os.environ.get('SITE_OUT', str(ROOT))        # where pages are written (the check writes to a temp folder)
IMG_SRC = str(ROOT / 'assets/img') + '/'           # base logo SVGs are always read from the repo
DOMAIN = 'madebyparadox.com'
EMAIL = 'hello@madebyparadox.com'
WHATSAPP = 'https://wa.me/message/EUSMYCICRRTSM1'   # WhatsApp Business chat link (QR card from Justine: assets/img/whatsapp-qr.webp)

APPS = [
  dict(k='staple', name='JustStaple', col='#F23B3B', colD='#F23B3B', tile='#F23B3B',
       line='All your PDF jobs, stapled together.',
       short='Combine, reorder, split and shrink PDFs.',
       about='Drop in your PDFs, put the pages in the order you want, and save one file. No account, no uploads, works offline.',
       feats=[('Combine', 'Merge any number of PDFs into one.'),
              ('Arrange', 'Drag pages into order. Rotate or delete the ones you don’t need.'),
              ('Split', 'Save some pages, or every page, as separate files.'),
              ('Shrink', 'Make big PDFs small enough to email.'),
              ('Fill in forms', 'Type into fillable forms and add a signature picture.'),
              ('Offline', 'Runs in your browser on your own computer: Windows, Mac or Linux.')],
       # plain-English section and screenshots (pictures come from the user guide's img/ folder)
       plain='JustStaple is a PDF helper that runs in your web browser. Drop in your files and every page is laid out in front of you like cards on a table: drag them into order, turn them the right way up, and take out the ones you don’t need. You can also type into a form, add your signature, highlight a line or black out private details, then save it all as one new PDF. Nothing is uploaded: it all happens on your own computer, even with no internet.',
       good=['You need to send several documents as one PDF.',
             'A scanned page came out sideways or in the wrong order.',
             'A form needs filling in and signing, and there’s no printer nearby.',
             'You want to hide a phone number or ID before you share a file.',
             'A file is too big to email.'],
       shots=[('start.png', 'Drop PDFs or pictures on the start screen.'),
              ('board.png', 'Every page as a card: drag, turn, delete or split.'),
              ('form.png', 'Fill in a form and sign it.'),
              ('redact.png', 'Black out private details before you share.')],
       seo=('JustStaple: Free PDF Tool to Combine, Reorder, Split and Sign PDFs',
            'Combine PDFs, put pages in order, split, shrink, fill in forms and sign, right in your browser. Free, works offline, and your files are never uploaded.'),
       facts=[('Price', 'Free. Pay what you feel, or nothing.'), ('Runs in', 'Your web browser. Install it from Chrome or Edge, or download one 2.4 MB file.'), ('Works on', 'Windows, Mac and Linux.'),
              ('Works offline', 'Yes, once installed or downloaded.'), ('Uploads', 'None. Files never leave your computer.'),
              ('Account', 'None needed.'), ('Does', 'Combine, reorder, rotate, delete, split, shrink, fill in, sign, highlight, black out.')],
       faq=[('Is JustStaple free?', 'Yes. There’s no price: pay what you feel, or nothing at all.'),
            ('Are my PDFs uploaded anywhere?', 'No. JustStaple opens, edits and saves everything inside your browser on your own computer. Nothing is uploaded.'),
            ('Does it work without internet?', 'Yes. Install it, or download the single 2.4 MB file, and it works offline.'),
            ('Can I fill in and sign a PDF form?', 'Yes. Type into fillable forms, add a signature picture, highlight text, or black out private details before you share.')],
       local=('HTML app', 'JustStaple is an HTML app: it runs in your web browser and stays on your own computer. Works on Windows, Mac and Linux.'),
       platform='Free · works offline', open='/staple/app/', privacy='/staple/app/privacy.html',
       # extra buttons after "Open": (label, link, download file name or '')
       more=[('Install the app', '/staple/app/?install', ''),
             ('Download (2.4 MB)', '/staple/download/JustStaple.html', 'JustStaple.html')],   # User guide button comes from src/guides/staple.md
       hint='<b>Install</b> keeps it on your computer with its own icon (Chrome or Edge), and it updates itself. <b>Download</b> is one file you can open in any browser or pass on, no internet needed. Your files never leave your computer. New to it? The <a href="/staple/guide/">user guide</a> walks through everything, with pictures (also as a <a href="/staple/guide/JustStaple-User-Guide.pdf" download>PDF</a>).'),
  dict(k='grade', name='JustGrade', col='#0F9A4B', colD='#0F9A4B', tile='#0F9A4B',
       line='Grades, sorted.',
       short='Mark a stack of OMR answer sheets in one go.',
       about='Scan a pile of OMR (bubble) answer sheets, give it the answer key, and get every score back, with the doubtful answers flagged for you to check. It reads DLI Form 6748a OMR sheets (ALCPT and Book Quiz), right here in your browser or as a Windows app, and everything stays on your own computer. Using a different OMR sheet? Ask, and we’ll build JustGrade to read yours.',
       feats=[('Batch grading', 'A whole class of scanned sheets at once.'),
              ('Phone camera', 'No scanner? Photograph the key and each sheet with your phone, in the browser.'),
              ('Key check', 'See how the answer key was read; blank or doubled key answers are flagged.'),
              ('Checks itself', 'Faint, blank and double marks are flagged, not guessed.'),
              ('Forgiving scans', 'Upside-down and slightly tilted pages still read.'),
              ('Review table', 'Right, wrong, blank and multiple answers in colour.'),
              ('Export', 'Scores out to a spreadsheet.'),
              ('Your own OMR sheet', 'Using a different answer sheet? <a href="mailto:hello@madebyparadox.com?subject=Custom%20OMR%20sheet%20for%20JustGrade">Send us a blank one</a> and we’ll build JustGrade to read it, then hand it over.')],
       plain='JustGrade marks multiple-choice tests for you. Scan the students’ bubble sheets into a PDF, give JustGrade the answer key, and it reads every sheet and works out each score in a few minutes. When a mark is faint, missing or filled in twice, it doesn’t guess: it flags that answer so you can look at the sheet and decide. No scanner? In the browser you can photograph the key and each sheet with your phone instead. When you’re happy, send the scores to Excel. Open it in your browser, with nothing to install, or download it for Windows. Either way it runs on your own computer, so names and scores never go online.',
       good=['You have a pile of answer sheets to mark by hand.',
             'You give ALCPT or Book Quiz tests on DLI Form 6748a sheets.',
             'You want to see which questions most students got wrong.',
             'You need the scores in a spreadsheet.'],
       shots=[('upload.webp', 'Add the answer key and the scanned sheets, then grade.'),
              ('results-cards.webp', 'The class at a glance, ready to export.'),
              ('students-table.webp', 'Every student, with anything to check flagged.'),
              ('view-window.webp', 'Open any sheet to see exactly what was read.')],
       seo=('JustGrade: OMR Answer Sheet Grader in Your Browser (ALCPT, Book Quiz)',
            'Grade a stack of scanned OMR bubble sheets in minutes, in your browser or on Windows. Reads DLI Form 6748a (ALCPT and Book Quiz), flags doubtful marks, exports scores to Excel. Free, and nothing is uploaded.'),
       facts=[('Price', 'Free. Pay what you feel, or nothing.'), ('Runs on', 'Your browser (Chrome or Edge) on Windows, Mac or Linux, or Windows as an app.'), ('Version', '1.3.0 in the browser, 1.2.2 for Windows'),
              ('Download', 'Nothing to download: open it in your browser. For Windows: a 116 MB portable .exe, or a 0.7 MB zip that needs Python, installed once.'),
              ('Reads', 'DLI Form 6748a OMR sheets: ALCPT (100 questions) and Book Quiz (50 questions). Other sheets on request.'),
              ('Exports', 'Excel and CSV, plus a printable colour PDF.'), ('Privacy', 'Sheets, rosters and scores never leave your computer, in the browser too.')],
       faq=[('Which answer sheets does JustGrade read?', 'DLI Form 6748a OMR sheets, for ALCPT (100 questions) and Book Quiz (50 questions). Using a different sheet? Send us a blank one and we’ll build JustGrade to read it.'),
            ('What happens when a mark is faint or doubled?', 'JustGrade doesn’t guess. It flags the answer so you can open the sheet, see what was read, and decide.'),
            ('Do I need to install anything?', 'No. Open JustGrade in your browser and start. For Windows there’s also a portable JustGrade.exe (no Python needed) and a zip version that needs Python, installed once.'),
            ('Are the answer sheets uploaded?', 'No. In the browser, JustGrade reads every sheet on your own computer: nothing is sent anywhere. It keeps your last batch in this browser so you can come back to it; Forget deletes it.'),
            ('Can I use my phone’s camera instead of a scanner?', 'Yes, in the browser version. Tap Use camera, photograph the answer key, then each sheet: every photo is read on the phone in a couple of seconds and shows its score. A photo that can’t be read safely asks for a retake instead of guessing.'),
            ('Does JustGrade work on a Mac?', 'Yes: open it in your browser. On a Mac (or Linux), use the browser version in Chrome or Edge; it gives the same results as the Windows app. The download is for Windows only.'),
            ('Is the browser version as accurate as the Windows app?', 'Yes. It uses the same PDF reader and the same image library, and gives the same answers, flags and scores on every test sheet we have.'),
            ('Can I get the scores into Excel?', 'Yes. Export to Excel or CSV, or print a colour PDF report.')],
       local=('HTML app', 'JustGrade runs right here in Chrome or Edge on Windows, Mac or Linux, with nothing to install. It reads every sheet on your own computer, gives the same results as the Windows app, and works offline once it’s loaded. Install it from the browser if you like.'),
       platform='Browser or Windows · free',
       open='/grade/app/',
       more=[('Download for Windows', 'https://github.com/Paradox-Hub12/madebyparadox/releases/download/justgrade-v1.2.2/JustGrade.exe', ''),
             ('Zip version', 'https://github.com/Paradox-Hub12/madebyparadox/releases/download/justgrade-v1.2.2/JustGRADE.zip', '')],
       hint='Browser version 1.3.0, Windows 1.2.2. <b>Open JustGrade</b> runs it in your browser, on a computer, phone or tablet: the first visit loads about 25 MB, then it works offline. No scanner? Choose <b>Use camera</b> and photograph the sheets. <b>Download for Windows</b> is a portable .exe you can run from anywhere (116 MB, no Python needed). The <b>zip version</b> needs Python, installed once: the user guide walks you through it. If Windows warns you, click More info → Run anyway. Answer sheets, rosters and scores never leave your computer. Need it for your own OMR sheet? <a href="mailto:hello@madebyparadox.com?subject=Custom%20OMR%20sheet%20for%20JustGrade">Ask us</a> and we’ll build it.'),
  dict(k='flix', name='JustFlix', col='#B07D00', colD='#FFC21A', tile='#FFC21A',
       line='Your films and shows, one shelf.',
       short='A home for the films and series on your PC.',
       about='Point it at your movie folder and get a proper library: posters, ratings, series and episodes, your own home videos, and a player that plays just about anything.',
       feats=[('One library', 'Films and series together, sorted out for you.'),
              ('Built-in player', 'Plays just about any video file.'),
              ('Your colour', 'Pick any theme colour. Yellow is just the default.'),
              ('Trailers', 'Watch the trailer before you commit.'),
              ('Install or carry it', 'A one-click installer, one portable file, or a browser version for Mac and Linux too.'),
              ('Private', 'Your library stays on your PC.')],
       plain='JustFlix turns a folder full of video files into something that looks like a streaming service. Point it at the folders where you keep films and series, and it finds the poster, rating, story and cast for each one and puts the episodes in order. Click a title to watch it in the built-in player, with subtitles, or add it to your watchlist for later. Your own home videos get a tidy place too. Nothing is uploaded: your library stays on your PC.',
       good=['Your films are spread across folders with messy file names.',
             'You want to know when a series you follow has new episodes.',
             'You want subtitles without hunting for them.',
             'You’d like your home videos in the same place as everything else.'],
       shotbg='#0B0B0E',   # the app is dark, so wide screenshots sit on dark
       shots=[('home.webp', 'Home: what’s new, then Continue Watching right where you stopped.'),
              ('series.webp', 'Ratings, new episodes out, and any episode you’re missing.'),
              ('subtitles.webp', 'Subtitles from the file, from your PC, or found online.'),
              ('movies.webp', 'Filter by language and genre, or sort.')],
       seo=('JustFlix: Movie and TV Library App for the Videos on Your PC',
            'Turn the films and series on your Windows PC into a library with posters, ratings, episodes, subtitles and a built-in player. Free, with no account.'),
       facts=[('Price', 'Free. Pay what you feel, or nothing.'), ('Runs on', 'Windows 10 and 11, or in your browser (Chrome or Edge) on Windows, Mac and Linux.'), ('Version', '1.2.9'),
              ('Download', 'A 141 MB installer or a 137 MB portable .exe for Windows. Or open it in your browser, nothing to download.'),
              ('Plays', 'Just about any video file, or opens it in another player.'),
              ('Subtitles', 'From inside the file, from your PC, or found online.'), ('Privacy', 'Your videos never leave your PC. No account, no tracking.')],
       faq=[('Is JustFlix free?', 'Yes. Pay what you feel, or nothing.'),
            ('Where do the posters and ratings come from?', 'JustFlix looks titles up by name on free public catalogues: Cinemeta for posters and details, and Wikidata for Rotten Tomatoes scores and languages. What it downloads is saved on your PC.'),
            ('Are my videos uploaded?', 'No. Your videos never leave your PC, and there’s no account or tracking.'),
            ('Can it find subtitles?', 'Yes. It lists subtitles inside the file and next to it, lets you add a .srt or .vtt file, and can search OpenSubtitles for you.')],
       local=('In your browser', 'JustFlix also runs in your browser: open it from this page in Chrome or Edge on Windows, Mac or Linux, and install it if you like. Your videos stay on your own computer.'),
       platform='Windows · free',
       dl=('Download JustFlix', 'https://github.com/Paradox-Hub12/madebyparadox/releases/download/justflix-v1.2.9/JustFlix-1.2.9-Setup.exe'),
       more=[('Open in your browser', '/flix/app/', ''),
             ('Portable version', 'https://github.com/Paradox-Hub12/madebyparadox/releases/download/justflix-v1.2.9/JustFlix-1.2.9-Portable.exe', ''),
             ('HTML file', '/flix/download/JustFlix.html', 'JustFlix.html')],
       hint='Version 1.2.9. <b>Download</b> installs the Windows app in one click (141 MB): it plays just about anything. <b>Open in your browser</b> runs JustFlix right here in Chrome or Edge on Windows, Mac or Linux, and you can install it from there; Dolby, DTS and some HEVC files play only in the Windows app. The <b>portable version</b> is one .exe you can run from anywhere (137 MB), and the <b>HTML file</b> is the browser version to keep. If Windows warns you, click More info → Run anyway. Your videos never leave your computer.'),
]

SERVICES = [
  dict(k='forge', name='JustForge', col='#2F7BF5', colD='#2F7BF5',
       seo=('JustForge: Website Design, Build and Hosting', 'We design, build and host your website on your own domain: business sites, portfolios, menus and bookings. See three sites we’ve made. Pay what you feel.'),
       line='Your website, forged.',
       short='Websites designed, built and hosted for you.',
       about='Tell us what you need online. We design it, build it, put it on your own domain, and keep it running.',
       feats=[('Design', 'A look that fits your business, on phone and desktop.'),
              ('Build', 'Fast, simple sites that are easy to update.'),
              ('Any kind', 'Business sites, portfolios, menus, bookings, small shops.'),
              ('Domain and email', 'We help you get your name and your address.'),
              ('Hosting', 'Your site online, secure, with HTTPS.'),
              ('Care', 'Changes and fixes after launch, when you need them.')],
       plain='JustForge makes websites. You tell us what the site is for and who it’s for; we design it, build it, put it on your own web address and keep it running. You don’t need to know anything technical: you get a site that looks right on a phone and a laptop, loads fast, and is easy to change later. The three sites below are our work.',
       good=['You need a website and don’t know where to start.',
             'Your current site looks dated or breaks on phones.',
             'You want people to find you, book you or read about you online.',
             'You’d like your own web address, with email to match.'],
       # 'Sites we've made': screenshots live in /forge/img/
       parts_over='Sites we’ve made',
       parts=[dict(t='Track Almanac', kind='Website · Formula 1 stats',
                   p='A Formula 1 fan site that puts the whole season on one screen: the next race with a countdown and the circuit map, and the standings after every round. Behind it sit every season since 1950, all-time records, a dictionary of F1 words and a race-prediction game.',
                   pts=['<b>Live season:</b> calendar, results and standings for drivers and teams.',
                        '<b>History:</b> every season since 1950, plus the all-time records.',
                        '<b>Predictor:</b> pick the top five and pole, then climb the leaderboard.',
                        '<b>Your way:</b> 12- or 24-hour times, km or miles, dark or light.'],
                   links=[('Visit trackalmanac.com', 'https://trackalmanac.com')],
                   shots=[('trackalmanac.jpg', 'Home: the season at a glance, the next race and the standings.'),
                          ('trackalmanac-standings.jpg', 'Standings, updated after every round.'),
                          ('trackalmanac-calendar.jpg', 'The calendar, with times in your own time zone.')]),
              dict(t='My Rough Page', kind='Website · Free online courses',
                   p='The home of free courses that explain each idea simply and give plenty of practice. Each course, like CBSE board exams or the digital SAT, has its own site and its own look; the home page brings them together, with no sign-up and no ads.',
                   pts=['<b>Courses:</b> CBSE and SAT open now, more exams on the way.',
                        '<b>Made for learning:</b> lessons, worked questions and practice tests.',
                        '<b>Free and open:</b> no sign-up, no ads.',
                        '<b>One family:</b> every course has its own look, under one name.'],
                   links=[('Visit myroughpage.com', 'https://myroughpage.com')],
                   shots=[('myroughpage-home.jpg', 'The home page: pick a course to begin.'),
                          ('myroughpage-courses.jpg', 'Open courses, and the exams coming next.')]),
              dict(t='ALC Book HUB', kind='Website · Study companion',
                   p='A self-study companion for the American Language Course, Books 1 to 30, in English and Arabic. Learners open any book and lesson for its grammar, words, dialogues and practice, look up any grammar point, and drill with flashcards.',
                   pts=['<b>Every lesson:</b> grammar with examples, vocabulary, dialogues and self-checks.',
                        '<b>Two languages:</b> Arabic on or off with one tap.',
                        '<b>Practice:</b> flashcards from one book or all 30, plus a dictionary.',
                        '<b>Comfortable:</b> read-aloud voice, dark mode, and it works offline.'],
                   links=[('Visit ALC Book HUB', 'https://alcbookhub.eltsupplement.xyz/')],
                   shots=[])],
       platform='Service · websites'),
  dict(k='craft', name='JustCraft', col='#9B5CF6', colD='#9B5CF6',
       seo=('JustCraft: Custom Apps and Office Automation for Your Daily Work', 'Apps built around your day-to-day work that automate repetitive office tasks, plus device management (MDM) for school iPads and Android tablets. Pay what you feel.'),
       line='The app you need, made to fit.',
       short='Custom apps and tools for the job you do.',
       about='We make apps built for your own day-to-day work. Tell us the task that eats your time, the copying, checking, sorting and re-typing you do every week, and we make a tool that does it for you, on the web, your desktop or your phone.',
       feats=[('HTML apps', 'Apps that run in your browser and stay on your computer. Windows, Mac and Linux, online or offline.'),
              ('Desktop apps', 'Windows apps you download and open.'),
              ('Phone apps', 'Apps for iPhone and Android, for your team or your customers.'),
              ('Automations', 'The boring, repeated steps, done for you.'),
              ('Forms and trackers', 'Collect, check and total things without the mess.'),
              ('Your brand', 'Your name, colours and logo on it.'),
              ('Support', 'Updates and fixes as your needs change.'),
              ('Devices for schools', 'Device management (MDM) for iPads, iPhones and Android tablets, set up for your school, college or institute.')],
       plain='Most office work has a few jobs that come round again and again: marking the same forms, merging the same files, copying numbers from one place to another, building the same report. JustCraft turns jobs like that into an app made just for you, so a morning of repetitive work becomes a few clicks. You tell us how you do it now; we build the tool around the way you already work, and keep it running as your needs change. We do the same for schools, colleges and other places of learning: device management (MDM) software for iOS and Android that sets up every iPad, phone and tablet the way your institute needs, with the right apps, Wi-Fi and restrictions, and an exam mode, and keeps them that way. We can build it to fit you, or set up and configure the system you already have.',
       good=['You do the same task by hand every day or every week.',
             'You copy information from one file or system into another.',
             'Checking or marking takes hours, and mistakes slip in.',
             'A spreadsheet has grown into something nobody trusts.',
             'Your team needs a form or tracker they can use without training.',
             'Ready-made apps do too much, or not quite the right thing.',
             'Your school’s iPads or tablets need setting up, and keeping set up, for class.'],
       parts_over='Apps we’ve made',
       parts=[dict(t='JustStaple', kind='Web app · PDF jobs',
                   p='Made for the office job of putting documents together: merging files, putting pages in order, filling in and signing forms, and blacking out private details before sending. It runs in the browser, works offline, and never uploads a file.',
                   pts=['<b>Before:</b> printing, scanning and re-scanning to get pages in order.',
                        '<b>After:</b> drag the pages where they go and save one PDF.'],
                   links=[('See JustStaple', '/staple/'), ('Open it', '/staple/app/')],
                   shots=[('/staple/guide/img/start.png', 'Drop in PDFs or pictures to start.'),
                          ('/staple/guide/img/form.png', 'Fill in a form and sign it.'),
                          ('/staple/guide/img/redact.png', 'Black out private details.')]),
              dict(t='JustGrade', kind='Windows app · Marking tests',
                   p='Made for teachers marking piles of OMR answer sheets by hand. Scan the stack, add the answer key, and every score comes back in minutes, with anything doubtful flagged and the results ready for Excel.',
                   pts=['<b>Before:</b> hours of marking sheets one by one, then typing the scores in.',
                        '<b>After:</b> one scan, one click, and a spreadsheet of scores.'],
                   links=[('See JustGrade', '/grade/')],
                   shots=[('/grade/guide/img/upload.webp', 'Add the key and the scanned sheets, then grade.'),
                          ('/grade/guide/img/results-cards.webp', 'The class at a glance, ready to export.'),
                          ('/grade/guide/img/students-table.webp', 'Every student, with anything to check flagged.')]),
              dict(t='JustFlix', kind='Windows and web app · Your film library',
                   p='Made to tidy up a folder full of films and series. It finds every title’s poster, rating and story, puts episodes in order, and plays them, so a messy folder becomes a library you can browse.',
                   pts=['<b>Before:</b> hunting through folders of oddly named files.',
                        '<b>After:</b> one library, with posters, ratings and a player.'],
                   links=[('See JustFlix', '/flix/'), ('Open it', '/flix/app/')],
                   shots=[('/flix/guide/img/home.webp', 'Home, with Continue Watching.'),
                          ('/flix/guide/img/series.webp', 'Ratings, new episodes and missing ones.'),
                          ('/flix/guide/img/subtitles.webp', 'Subtitles found for you.')])],
       platform='Service · apps and software'),
  dict(k='draft', name='JustDraft', col='#0A968F', colD='#0A968F',
       seo=('JustDraft: Reports, Presentations, Manuals and SOPs Written for You', 'Send your notes and the deadline; get back a clear report, deck, manual, SOP or fillable form, ready to send or print. Pay what you feel.'),
       line='Documents that do the job.',
       short='Reports, decks, manuals and forms, done properly.',
       about='Send us the notes, the numbers and the deadline. You get back a document that is clear, consistent and ready to send.',
       feats=[('Reports', 'From rough notes to a finished, readable report.'),
              ('Presentations', 'Decks that are easy to follow.'),
              ('Manuals and SOPs', 'Step-by-step guides people actually use.'),
              ('Forms and templates', 'Fillable forms and reusable templates.'),
              ('Brand kits', 'Logos, colours and type, written down.'),
              ('Editing', 'Tidy up, restructure and proofread what you have.')],
       plain='JustDraft turns rough notes into finished documents. Send what you have (bullet points, an old version, the numbers, the deadline) and get back a report, deck, manual or form that reads clearly, looks consistent, and is ready to send or print. The user guides for our own apps on this site were made the same way.',
       good=['You have the content but no time to shape it.',
             'A manual or SOP is out of date and nobody follows it.',
             'You need a presentation people can actually follow.',
             'Your forms are paper-only or hard to fill in.'],
       platform='Service · documents and design'),
  dict(k='figure', name='JustFigure', col='#E0368F', colD='#E0368F',
       seo=('JustFigure: Power BI Dashboards, Excel Models and Data Analysis', 'We clean messy spreadsheets, build Excel models and Power BI dashboards, set up refreshes, and explain what your numbers say in plain words. Pay what you feel.'),
       line='Your numbers, figured out.',
       short='Spreadsheets, Power BI dashboards and analysis from your data.',
       about='Send us the spreadsheet nobody wants to open. We clean it, work out what it says, and give it back as answers you can use: in Excel, or as a Power BI dashboard your whole team can open.',
       feats=[('Clean-up', 'Messy data made consistent and usable.'),
              ('Spreadsheets', 'Trackers and models with formulas that work.'),
              ('Power BI dashboards', 'Interactive reports built from your data: click a month, a team or a product and every chart follows.'),
              ('Power BI set-up', 'We connect your sources (Excel, SharePoint, databases), set up refreshes, and share it safely with the right people.'),
              ('Fix or improve Power BI', 'Already have reports? We tidy the data model, speed them up and fix measures that don’t add up.'),
              ('Analysis', 'What changed, why, and what to do about it.'),
              ('Reports', 'Findings written up in plain language.'),
              ('Regular updates', 'Monthly or weekly reports, kept up to date.')],
       plain='JustFigure makes sense of your numbers. Send the spreadsheet as it is, however messy. We tidy it up, build the formulas and charts, and tell you in plain words what it shows. If you need the same report every week or month, we set it up so updating it takes minutes, not hours. For teams, we can build it in Power BI: an interactive dashboard that refreshes from your data on its own, so everyone sees the same, current numbers.',
       good=['Your data lives in several sheets that don’t agree.',
             'You spend hours each month making the same report.',
             'Your manager or team needs a one-page dashboard.',
             'You want Power BI but don’t know where to start, or your reports are slow or wrong.',
             'You think the numbers are telling you something but can’t see what.'],
       platform='Service · data and analysis'),
  dict(k='seen', name='JustSeen', col='#E2563F', colD='#E2563F',
       seo=('JustSeen: Logo Design and Brand Identity with a Brand Guide', 'A logo, colours, fonts and a simple brand guide, plus business cards, printed calendars and other print. New brands or a refresh. Pay what you feel.'),
       line='Get seen.',
       short='Logos, colours and a full brand, so people notice you.',
       about='A brand is how people find you and remember you. We make yours from scratch or tidy up the one you have: the logo, the colours, the fonts, and a simple guide so everything you put out looks like you.',
       feats=[('Logo', 'A main logo plus the smaller versions you need: icon, stacked, one colour.'),
              ('Colours', 'A palette that works on screens and in print, light and dark.'),
              ('Fonts', 'Type that suits you, and the rules for using it.'),
              ('Brand guide', 'One document that shows how to use it all.'),
              ('Ready-made files', 'Social profile images, QR codes, letterheads and more.'),
              ('Business cards', 'Cards in your brand, designed and ready for the printer.'),
              ('Calendars and print', 'Wall and desk calendars, flyers and posters, made to print.'),
              ('Refresh', 'Already have a brand? We sharpen it without starting over.')],
       plain='JustSeen gives you a look people remember. We design your logo, choose your colours and fonts, and write it all down in a short guide, then hand over ready-made files for your social profiles, documents and signs. We also design the things you print: business cards, calendars for the wall or the desk, flyers and posters, sent as print-ready files. Made by Paradox and every Just app were branded this way.',
       good=['You’re starting something and want it to look the part.',
             'Your logo is blurry, old, or different everywhere.',
             'You need files for social media, print and the web.',
             'Different people make your materials and nothing matches.',
             'You need business cards, a calendar or flyers that look like you.'],
       platform='Service · branding and print'),
]
HOME_STEPS = [('Tell us the job', 'The task that eats your time: the copying, checking, sorting and re-typing.'),
              ('We build it', 'A custom app or AI workflow made around the way you already work.'),
              ('You try it', 'Use it on your real work. We change it until it fits.'),
              ('Pay what you feel', 'Pay what it’s worth to you. Don’t like it? Pay nothing.')]
STEPS = [('Tell us', 'What you need, who it is for, and when.'),
         ('Plan', 'We send back a short plan of what we\u2019ll make.'),
         ('Make', 'We make it and show you along the way.'),
         ('Hand over', 'You get it, with help after launch. Then you pay what you feel it\u2019s worth.')]

# Learning: the learning company, Made by Paradox. Its sites live on their own domains (site=).
LEARN = [   # shown under Products on the home page for now (Justine, 2 Dec)
  dict(k='know', name='JustKnow', col='#5E8F0C', colD='#5E8F0C', tile='#5E8F0C',
       seo=('JustKnow: Free Online Classes, Moodle LMS Set-up and Learning Games', 'Free online classes for CBSE and the digital SAT on My Rough Page, Moodle learning platforms set up or built for schools, and learning games for every age.'),
       line='Whatever you need to know.',
       short='Online classes, learning platforms and learning games.',
       about='JustKnow is the learning side of Made by Paradox: free online classes on My Rough Page, learning platforms set up or built for schools, colleges and training centres, and games that turn practice into play.',
       feats=[('My Rough Page', 'Free online classes for exams: lessons, worked answers and practice. No sign-up, no ads.'),
              ('Moodle, set up for you', 'A ready-to-use Moodle site for your school, college or training centre.'),
              ('Courses made for you', 'Custom Moodle courses: lessons, quizzes, assignments and progress tracking.'),
              ('LMS from scratch', 'When Moodle isn’t the right fit, a learning platform made just for you.'),
              ('Learning games', 'Games for every age, and great for kids: practice that feels like play.'),
              ('More to come', 'New exams, subjects and skills, added one at a time.')],
       # the three parts of JustKnow, each with screenshots (files in /know/img/)
       parts=[dict(t='My Rough Page', kind='Free online classes',
                   p='The front door to JustKnow’s classes. Every idea is explained simply, every question is worked through step by step, and there’s plenty to practise. It’s free, with no sign-up and no ads, and each exam gets its own site, made for the students who take it.',
                   pts=['<b>CBSE Class 10:</b> Science, Maths and Social Science, with lessons, NCERT solutions, board questions, practice and chapter tests.',
                        '<b>SAT:</b> Reading and Writing and Math lessons, practice with feedback, and full-length practice tests with a score report.',
                        '<b>Coming next:</b> NAPLAN (Australia), then more exams such as the ACT, AP, 11+, GCSE and IELTS.'],
                   shots=[('myroughpage.jpg', 'My Rough Page: pick your course.'),
                          ('cbse.jpg', 'CBSE: lessons, NCERT solutions and practice for Class 10.'),
                          ('sat.jpg', 'SAT: lessons, practice and full-length tests with your progress.')],
                   links=[('Open My Rough Page', 'https://myroughpage.com'), ('CBSE', 'https://cbse.myroughpage.com'), ('SAT', 'https://sat.myroughpage.com')]),
              dict(t='Learning platforms (LMS)', kind='For schools, colleges and training centres',
                   p='A learning management system (LMS) is the online home for a school’s courses: lessons, quizzes, assignments, marks and progress, all in one place. We set one up on Moodle, the free, open-source platform used by schools and universities around the world, or build one from scratch when you need something of your own.',
                   pts=['<b>Moodle set-up:</b> installed, hosted and ready to use, with your logo and colours.',
                        '<b>Custom Moodle courses:</b> your material turned into lessons, quizzes and assignments, with progress tracking.',
                        '<b>Accounts and reports:</b> teachers and students set up, enrolments, and reports on how classes are doing.',
                        '<b>LMS from scratch:</b> a learning platform built just for you, when Moodle isn’t the right fit.',
                        '<b>Example:</b> an English Language Training Portal on Moodle, with study hubs and a learning game linked from its front page.'],
                   shots=[('lms.jpg', 'An English Language Training Portal, built on Moodle.')],
                   links=[('See an example', 'https://eltsupplement.xyz'), ('Ask about an LMS', 'mailto:hello@madebyparadox.com?subject=JustKnow%20LMS')]),
              dict(t='Learning games', kind='For every age, great for kids',
                   p='Games that turn practice into a mission. Players move through levels, earn points and medals, and come back for more, learning as they go. They work for every age group and are especially good for children.',
                   pts=['<b>Example: Operation Iron Fleet.</b> 30 “books” across five acts on a fleet chart, from The Academy to The Iron Sea.',
                        'Earn XP and medals, watch your accuracy, and take on daily orders.',
                        'Labels in English and Arabic.',
                        'Need a game for your class or subject? We make them to order.'],
                   shots=[('game.jpg', 'Operation Iron Fleet: the fleet chart, with five acts and 30 books.')],
                   links=[('Play Operation Iron Fleet', 'https://game.eltsupplement.xyz'), ('Ask about a game', 'mailto:hello@madebyparadox.com?subject=JustKnow%20learning%20game')])],
       platform='Web',
       site=('Open My Rough Page', 'https://myroughpage.com'),
       more=[('CBSE', 'https://cbse.myroughpage.com', ''),
             ('SAT', 'https://sat.myroughpage.com', '')]),
]

def new_tab(h):
    """Web apps (/<key>/app/) and other websites open in a new tab; downloads and our own pages don't."""
    if '/app/' in h and not h.endswith('.html'): return ' target="_blank" rel="noopener"'
    if h.startswith('http') and not re.search(r'\.(zip|exe|msi|html|pdf|dmg|apk)$', h.split('?')[0]): return ' target="_blank" rel="noopener"'
    return ''


def extra_buttons(a):
    """Ghost buttons after "Open X". With `more`, Privacy moves into the hint."""
    if not a.get('more'):
        return f'<a class="btn ghost" href="{a["privacy"]}">Privacy</a>'
    return ''.join(f'<a class="btn ghost" href="{h}"{new_tab(h)}' + (f' download="{d}"' if d else '') + f'>{t}</a>'
                   for t, h, d in a['more'])


def hint_html(a):
    if a.get('more') and a.get('privacy'):
        return a['hint'] + f' <a href="{a["privacy"]}">Privacy</a>'
    return a['hint']


# ===================== PAGE TEMPLATES (content above, layout below) =====================
# Design: dark, one live accent colour, a hand of playing cards that deals out into Products and Services,
# dealt-card menus, colour curtain between pages. Styles and behaviour: src/site/style/ (built into assets/).
import sys, hashlib
sys.path.insert(0, str(ROOT / 'src/brand'))
from boxy import boxword          # needs shapely: pip install shapely
e = html.escape
STYLE = ROOT / 'src/site/style'
UPDATED = '8 December 2026'       # shown on the Privacy, Terms and Disclaimer pages

for a in APPS: a['svc'], a['learn'] = False, False
for a in SERVICES: a['svc'], a['learn'] = True, False
for a in LEARN: a['svc'], a['learn'] = False, True
KIND = {'staple': 'PDF tool', 'grade': 'OMR sheet grading', 'flix': 'Movie & TV library', 'know': 'Learning',
        'forge': 'Websites', 'craft': 'Apps & software', 'draft': 'Documents & design', 'figure': 'Data & analysis', 'seen': 'Branding & print'}
for a in APPS + SERVICES + LEARN:
    a['kind'] = ('Service' if a['svc'] else 'Product') + ' · ' + KIND.get(a['k'], a['name'][4:])
ALLM = APPS + LEARN + SERVICES                     # JustKnow sits under Products for now
GROUPS = {
    'products': dict(title='Products', h='Apps and classes you can use.', p='One job each. Open them in your browser, download them, or join a class. Pay what you feel.', items=APPS + LEARN),
    'services': dict(title='Services', h='Made for you.', p='Tell us what you need and we make it. Pay what you feel, or nothing if you don’t like it.', items=SERVICES),
}
SEO_HOME = ('Made by Paradox: Custom Apps and AI Workflows, Built Around Your Business',
            'Made by Paradox builds custom apps and AI workflows that make work easier. Plus free small apps, websites and online classes. Pay what you feel.')
# The main line (Justine, 7 Dec 2026). LINE_EASIER and LINE_HATE are supporting lines for other places.
MAIN_LINE = 'Custom apps and AI workflows, built around your business.'
LINE_EASIER = 'Made by Paradox builds custom apps and AI workflows that make work easier.'
LINE_HATE = 'We turn the work you hate into an app that does it for you.'
LOCAL_NOTE = 'Many of our apps are HTML apps: they run in your web browser, stay on your own computer, and work on Windows, Mac and Linux.'
SEO_GROUP = {'products': ('Products: Free Apps for PDFs, OMR Grading, Films and Learning', 'JustStaple (PDF tool), JustGrade (OMR answer sheet grader), JustFlix (film and TV library) and JustKnow (free online classes). Free; pay what you feel.'),
             'services': ('Services: Websites, Custom Apps, Documents, Power BI and Branding', 'Websites, custom apps and office automation, documents and SOPs, Excel and Power BI dashboards, and branding, made for you. Pay what you feel.')}
SERVICE_FAQ = [('How much does it cost?', 'There’s no price list: you pay what you feel when it’s done, or nothing if you don’t like it. The only exception is anything bought in your name, like a domain or paid hosting, which is paid at cost and agreed first.'),
               ('How do I start?', 'Email hello@madebyparadox.com or send a WhatsApp message with what you need, when you need it by, and anything you already have. We reply with a short plan.'),
               ('Do you work with people outside my country?', 'Yes. Everything is done online, by email, WhatsApp and shared files.'),
               ('Can you change it later?', 'Yes. Changes and fixes after hand-over are part of the service, whenever you need them.')]
# JustCraft adds one question about device management for schools (Justine, 14 Dec 2026)
CRAFT_FAQ = [('Can you manage our school’s iPads and Android tablets?', 'Yes. We make device management (MDM) for iOS and Android that sets up every device for your school, college or institute: the apps it needs, Wi-Fi, restrictions, exam mode and lost devices. We can build it to fit you, or set up and configure the MDM system you already use. Tell us how many devices you have and how they’re used.')]
next(x for x in SERVICES if x['k'] == 'craft')['faq'] = CRAFT_FAQ + SERVICE_FAQ
JUSTON = {'flix': '#7A5600'}   # JUST on a coloured curtain: paper, except on yellow
LEAD = MAIN_LINE + ' The slow, repetitive parts of your work, done for you. Plus small apps you can use for free, websites, documents, dashboards and online classes.'
WHY_H = 'Driven by passion.'
WHY_P = 'Every app and every service here comes from the same place: passion for making things properly. Someone needs something, and making it well is the fun part. That’s why the apps do one job without the clutter, and why the services have no price list.'
FOOTER_LINKS = [('About', '/about/'), ('Contact', '/contact/'), ('Privacy Policy', '/privacy/'), ('Terms of Use', '/terms/'),
                ('Disclaimer & Copyright', '/disclaimer/'), ('Site map', '/site-map/')]

# ---------- boxy app names, inline (fill = currentColor, square stop = app colour) ----------
def _d(g):
    out = ''
    for p in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
        for ring in [p.exterior, *p.interiors]:
            out += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in list(ring.coords)[:-1]) + 'Z'
    return out
NAMES = {}
for a in ALLM:
    g, w = boxword(a['name'][4:].upper()); NAMES[a['k']] = (_d(g), w)
def name_svg(k, cls='nm', dot='var(--c)'):
    d, w = NAMES[k]
    return (f'<svg class="{cls}" viewBox="0 0 {w+30:.0f} 88" aria-hidden="true" focusable="false" style="--ar:{(w+30)/88:.3f}">'
            f'<path d="{d}" fill="currentColor"/><rect x="{w+10:.0f}" y="68" width="20" height="20" fill="{dot}"/></svg>')

def inline_logo(name, cls):
    """The MADE BY PARADOX logo inline, so MADE BY and the X follow the page's live accent colour."""
    t = open(IMG_SRC + name).read()
    return t.replace('fill="#FF5B1F"', 'fill="currentColor"').replace('role="img"', f'class="{cls}" role="img"', 1)

def words(text):
    return ' '.join(f'<span class="w"><span style="--i:{i}">{w}</span></span>' for i, w in enumerate(text.split(' ')))

def breathe_words(t):
    out, i, ws = [], 0, t.split(' ')
    for wi, w in enumerate(ws):
        chars = ''.join(f'<span class="ch" style="--i:{i+j}">{ch}</span>' for j, ch in enumerate(w)); i += len(w) + 1
        out.append(f'<span class="wd" aria-hidden="true">{chars}{"<span class=dot>.</span>" if wi == len(ws) - 1 else ""}</span>')
    return ' '.join(out)

def lockup(a):
    """JUST in the app colour, the name in paper, square stop in the app colour."""
    return f'<span class="lk" aria-hidden="true"><span class="jw"><span class="j">JUST</span></span>{name_svg(a["k"])}</span>'

def corner(a, where='br'):
    return f'<span class="idx {where}" aria-hidden="true"><img src="/assets/img/just{a["k"]}-icon.svg" alt=""></span>'

def card(a, i):
    """A playing card: the app's square icon as the corner mark (a small mirrored one opposite), then the app."""
    return (f'<a class="pc" href="/{a["k"]}/" data-card="{a["k"]}" data-name="{a["name"]}" style="--c:{a["colD"]};--i:{i}">'
            f'<span class="face">{corner(a)}<img class="ic" src="/assets/img/just{a["k"]}-icon.svg" alt="">'
            f'<span class="sr">{a["name"]}: </span>{lockup(a)}<span class="sh">{a["short"]}</span>'
            f'<span class="go">Open <span class="arr">→</span></span></span></a>')

def mini(a, i):
    return (f'<a class="mcard" href="/{a["k"]}/" data-mcard="{a["k"]}" style="--c:{a["colD"]};--i:{i}">'
            f'<span class="mface"><img class="ic" src="/assets/img/just{a["k"]}-icon.svg" alt="">'
            f'<span class="sr">{a["name"]}: </span>{lockup(a)}<span class="sh">{a["short"]}</span></span></a>')

CHEV = '<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def mega(g):
    G = GROUPS[g]
    return (f'<div class="mega" id="mega-{g}" data-mega="{g}" role="region" aria-label="{G["title"]}" style="--n:{len(G["items"])}">'
            f'<div class="mintro"><p class="over">{G["title"]}</p><p class="mh">{G["h"]}</p><p class="mp">{G["p"]}</p>'
            f'<a class="mall" href="/{g}/">All {G["title"].lower()} <span class="arr">→</span></a></div>'
            f'<div class="mcards">{"".join(mini(a, i) for i, a in enumerate(G["items"]))}</div></div>')

def bundle(names):
    return '\n'.join((STYLE / n).read_text().rstrip() for n in names) + '\n'
SITE_CSS, SITE_JS = bundle(['base.css', 'site.css']), bundle(['motion.js', 'site.js'])
VER = hashlib.sha1((SITE_CSS + SITE_JS).encode()).hexdigest()[:8]   # browsers fetch changed files at once

# ---------- the shell every page shares ----------
import json, datetime
SITE = 'Made by Paradox'
ORG_ID = f'https://{DOMAIN}/#org'
BODY_HASH = {}            # path -> hash of the page content (for sitemap <lastmod>)
def og_slug(path):
    p = path.strip('/').replace('/', '-').replace('.html', '')
    return 'home' if p in ('', '404') else p
def jsonld(*items):
    items = [i for i in items if i]
    if not items: return ''
    data = items[0] if len(items) == 1 else {'@context': 'https://schema.org', '@graph': [{k: v for k, v in i.items() if k != '@context'} for i in items]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>\n'
def crumbs(*pairs):
    """BreadcrumbList: ('Home', '/'), ('Products', '/products/'), ..."""
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': f'https://{DOMAIN}{u}'} for i, (n, u) in enumerate(pairs)]}

def page(title, desc, body, path, key=None, bodycls='', accent=None, ld=()):
    sfx = f'-{key}' if key else ''
    style = f' style="--c:{accent};--accent:{accent};--g1:{accent};--g2:{accent}"' if accent else ''
    names = ''.join(f'<span data-k="{x["k"]}" data-c="{x["colD"]}" data-j="{JUSTON.get(x["k"], "#F6F3EC")}">{name_svg(x["k"], "nm", "currentColor")}</span>' for x in ALLM)
    mob = ''.join(f'<p class="over">{GROUPS[g]["title"]}</p><div class="mcards">{"".join(mini(a, i) for i, a in enumerate(GROUPS[g]["items"]))}</div><a class="mall" href="/{g}/">All {g} <span class="arr">→</span></a>' for g in GROUPS)
    dd = lambda g: (f'<div class="dd" data-dd="{g}"><a class="ddl" href="/{g}/">{GROUPS[g]["title"]}</a>'
                    f'<button type="button" class="ddb" aria-expanded="false" aria-controls="mega-{g}" aria-label="Show {g}">{CHEV}</button></div>')
    links = ''.join(f'<a href="{u}">{t}</a>' for t, u in FOOTER_LINKS)
    BODY_HASH[path] = hashlib.sha1((title + desc + body).encode()).hexdigest()[:12]
    return f'''<!DOCTYPE html>
<html lang="en" class="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{'noindex' if path == '/404.html' else 'index,follow,max-image-preview:large,max-snippet:-1'}">
<link rel="canonical" href="https://{DOMAIN}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="https://{DOMAIN}{path}">
<meta property="og:image" content="https://{DOMAIN}/assets/og/{og_slug(path)}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">{f'''
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">''' if path == '/' else ''}
<meta name="theme-color" content="#0E0D11">
<link rel="icon" href="/assets/img/paradox-mark{sfx}.svg" type="image/svg+xml">
<link rel="icon" href="/assets/img/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
{jsonld(*ld)}
<link rel="preload" href="/assets/fonts/ChakraPetch-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={VER}">
<script src="/assets/site.js?v={VER}" defer></script>
</head>
<body class="vm {bodycls}"{style}>
<div class="glow" aria-hidden="true"><i class="g1"></i><i class="g2"></i></div>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<a class="home" href="/" aria-label="Made by Paradox: home">{inline_logo('made-by-paradox-stacked-reverse.svg', 'mbp')}</a>
<nav class="mnav" aria-label="Main">{dd('products')}{dd('services')}<a href="/contact/">Contact</a></nav>
<button type="button" class="menub" aria-expanded="false" aria-controls="mob"><span>Menu</span><i></i></button>
</header>
{mega('products')}{mega('services')}
<div class="mob" id="mob" role="dialog" aria-label="Menu" aria-modal="true">{mob}<a class="mcontact" href="/contact/">Contact · {EMAIL}</a><a class="mcontact" href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp us</a></div>
<main id="main">
{body}
</main>
<footer class="foot"><div class="row">
<div class="sign">{inline_logo('made-by-paradox-inline-reverse.svg', 'mbi')}</div>
<nav class="flinks" aria-label="About this site">{links}<button type="button" class="cookieb" aria-haspopup="dialog">Cookie settings</button></nav>
</div>
<div class="frow2"><small>Apps, services and learning. Made by Paradox. Say hello: <a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp</a> · © 2026 Made by Paradox</small></div>
</footer>
<dialog class="cookie" aria-labelledby="ck-h"><h2 id="ck-h">No cookies here<span class="dot">.</span></h2>
<p>This site doesn’t use cookies, analytics, ads or trackers, so there’s nothing to switch on or off.</p>
<p>While a tab is open, it keeps two small notes in your browser: the last card you opened and where you were on the page, so Back takes you to the same spot. They never leave your device and disappear when you close the tab.</p>
<p class="done">Cleared.</p>
<div class="acts"><button type="button" class="btn ghost ck-clear">Clear them now</button><button type="button" class="btn ck-close">Close</button></div></dialog>
<div class="curtain" aria-hidden="true"><div class="cin"><span class="just">JUST</span><span class="cname"></span></div></div>
<template id="names">{names}</template>
</body>
</html>
'''

# ---------- home ----------
def home():
    rows = ''.join(f'<span class="row" style="--c:{a["colD"]}" data-k="{a["k"]}">{name_svg(a["k"])}</span>' for a in ALLM * 3)
    data = ''.join(f'<span data-k="{a["k"]}" data-c="{a["colD"]}" data-kind="{e(a["kind"])}" data-line="{e(a["line"])}" data-name="{a["name"]}"></span>' for a in ALLM)
    pips = ''.join(f'<button type="button" class="pip" data-go="{i}" style="--c:{a["colD"]}" aria-label="Show {a["name"]}"></button>' for i, a in enumerate(ALLM))
    def grp(g, off):
        G = GROUPS[g]
        cards = ''.join(card(a, i + off) for i, a in enumerate(G['items']))
        return (f'<div class="grp" id="{g}"><a class="ghead" href="/{g}/"><span class="gt">{G["title"]}<span class="dot">.</span></span>'
                f'<span class="gs">{G["h"]} <span class="all">See all <span class="arr">→</span></span></span></a><div class="cards r{len(G["items"])}" style="--n:{len(G["items"])};--mx:{max(len(x['items']) for x in GROUPS.values())}">{cards}</div></div>')
    why = ' '.join(f'<span class="ww">{w}</span>' for w in WHY_P.split(' '))
    a0 = ALLM[0]
    body = f'''<section class="mhero wrap">
<div class="hl">
<p class="over">Made by Paradox · custom apps and AI workflows</p>
<h1 class="breathe" aria-label="Just what you need.">{breathe_words("Just what you need")}</h1>
<p class="lead">{LEAD}</p>
<div class="acts"><a class="btn" href="#deck" data-jump="products">See everything <span class="arr">↓</span></a><a class="btn ghost" href="/contact/">Tell us the job</a></div>
</div>
<div class="hr">
<div class="drum" aria-hidden="true"><span class="jw"><span class="just">JUST</span></span><span class="win"><span class="reel">{rows}</span></span></div>
<div class="sinfo" aria-live="polite"><p class="over skind">{a0["kind"]}</p><p class="sline">{a0["line"]}</p><a class="sopen" href="/{a0["k"]}/" data-scard="{a0["k"]}" style="--c:{a0["colD"]}">Open {a0["name"]} <span class="arr">→</span></a></div>
<div class="pips">{pips}</div>
<div hidden class="sdata">{data}</div>
</div>
</section>
<section class="deck" id="deck" aria-label="Products and services">
<div class="stage">
<div class="dtitle" aria-hidden="true"><h2>Pick a card<span class="dot">.</span></h2><p>Hover to look closer. Scroll to deal them out.</p></div>
<div class="board">{grp('products', 0)}{grp('services', len(GROUPS['products']['items']))}</div>
</div>
</section>
<section class="sec"><div class="wrap"><p class="over">How it works</p><h2 class="wh">{LINE_HATE[:-1]}<span class="dot">.</span></h2><div class="steps">{''.join(f'<div data-reveal style="--i:{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(HOME_STEPS))}</div><div class="localbar wide"><p class="lb-t">HTML apps</p><p class="lb-h"><span>Runs in your browser</span><span>Stays on your computer</span><span>Windows · Mac · Linux</span></p><p class="lb-n">{LOCAL_NOTE} Nothing to install, nothing uploaded.</p></div></div></section>
<section class="sec why" id="why"><div class="wrap"><p class="over">Why</p><h2>{WHY_H}</h2><p class="scrub">{why}</p></div></section>'''
    org = {'@context': 'https://schema.org', '@type': 'Organization', '@id': ORG_ID, 'name': SITE, 'url': f'https://{DOMAIN}/',
           'logo': {'@type': 'ImageObject', 'url': f'https://{DOMAIN}/assets/img/made-by-paradox-logo.png', 'width': 512, 'height': 512},
           'email': EMAIL, 'description': LEAD,
           'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'customer support', 'email': EMAIL, 'url': WHATSAPP, 'availableLanguage': ['English']}],
           'makesOffer': [{'@type': 'Offer', 'itemOffered': {'@id': f'https://{DOMAIN}/{a["k"]}/#{"service" if a in SERVICES else "app"}'}} for a in APPS + SERVICES]}
    site = {'@context': 'https://schema.org', '@type': 'WebSite', '@id': f'https://{DOMAIN}/#website', 'name': SITE,
            'alternateName': ['madebyparadox.com', 'MADE BY PARADOX'], 'url': f'https://{DOMAIN}/', 'publisher': {'@id': ORG_ID}, 'inLanguage': 'en'}
    return page(SEO_HOME[0], SEO_HOME[1], body, '/', bodycls='is-home', ld=(org, site))

# ---------- Products / Services pages ----------
PRICE_PRODUCT = ('<section class="sec price"><div class="wrap"><p class="over">Price</p><h2 data-reveal>Pay what you feel.</h2><p class="lead" style="margin-top:14px">Made with passion, not for the money. Use it, and if it helps, pay what it’s worth to you.</p>'
                 '<div class="promise" data-reveal><h3>Don’t like it? Pay nothing. Keep it anyway.</h3><p>No trial that runs out, no features locked away.</p></div></div></section>')
PRICE_SERVICE = ('<section class="sec price"><div class="wrap"><p class="over">Price</p><h2 data-reveal>Pay what you feel.</h2><p class="lead" style="margin-top:14px">We do this out of passion for making things, not for the money. So there’s no price list. It’s up to you: pay what the work is worth to you, even if that’s the bare minimum. Almost free is fine. We do the job properly either way.</p>'
                 '<div class="promise" data-reveal><h3>Don’t like it? Pay nothing. Keep it anyway.</h3><p>If what we make isn’t for you, you owe us nothing for the work, and it’s still yours to keep.</p></div>'
                 '<p class="small">The only exception: things we buy in your name, like a domain or paid hosting, are paid at cost, because they belong to you. We always ask before buying anything.</p></div></section>')
def steps_sec():
    st = ''.join(f'<div data-reveal style="--i:{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(STEPS))
    return f'<section class="sec"><div class="wrap"><p class="over">How it works</p><div class="steps">{st}</div></div></section>'

def work_strip():
    """Services page: the websites JustForge has made, each linking to its write-up on /forge/."""
    f = next(a for a in SERVICES if a['k'] == 'forge')
    tiles = ''
    for i, pt in enumerate(f.get('parts', [])):
        pic = (f'<img src="/forge/img/{pt["shots"][0][0]}" alt="" loading="lazy" decoding="async">' if pt['shots']
               else f'<span class="wt-name">{pt["t"]}</span>')
        tiles += (f'<a class="wtile" href="/forge/#work" data-reveal style="--i:{i};--c:{f["colD"]}"><span class="wt-pic">{pic}</span>'
                  f'<span class="wt-t">{pt["t"]}</span><span class="wt-k">{pt["kind"].split(" · ")[-1]}</span></a>')
    if not tiles: return ''
    return (f'<section class="sec"><div class="wrap"><p class="over">Our work</p><h2 class="wh">Sites we’ve made<span class="dot">.</span></h2>'
            f'<div class="wtiles">{tiles}</div><p style="margin-top:18px"><a class="btn ghost" href="/forge/#work">See them on JustForge <span class="arr">→</span></a></p></div></section>')

def group(g):
    G = GROUPS[g]; other = 'services' if g == 'products' else 'products'; O = GROUPS[other]
    cards = ''.join(card(a, i) for i, a in enumerate(G['items']))
    extra = work_strip() + steps_sec() + PRICE_SERVICE + faq_sec(SERVICE_FAQ, 'Questions about services') if g == 'services' else PRICE_PRODUCT
    body = f'''<section class="ghero wrap">
<a class="backlink" href="/#deck" data-mback><span>←</span> Home</a>
<p class="over">{G["title"]} · {len(G["items"])}</p>
<h1 class="words">{words(G["title"])}<span class="dot">.</span></h1>
<p class="gsub">{G["h"]}</p>
<p class="lead">{G["p"]}</p>
</section>
<section class="wrap"><div class="cards dealt r{len(G['items'])}" style="--n:{len(G['items'])}">{cards}</div></section>
{extra}
<section class="sec"><div class="wrap"><a class="cross" href="/{other}/"><span class="over">Also made by Paradox</span><span class="ct">{O["title"]}<span class="dot">.</span></span><span class="cs">{O["h"]} <span class="arr">→</span></span></a></div></section>'''
    lst = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': G['title'],
           'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f'https://{DOMAIN}/{a["k"]}/', 'name': a['name']} for i, a in enumerate(G['items'])]}
    return page(SEO_GROUP[g][0], SEO_GROUP[g][1], body, f'/{g}/', bodycls=f'is-group is-{g}',
                ld=(crumbs(('Home', '/'), (G['title'], f'/{g}/')), lst))

# ---------- one page per app / service ----------

# ---------- user guides: src/guides/<key>.md → /<key>/guide/ (written by each app's chat) ----------
import re
GUIDES = ROOT / 'src/guides'
def guide_src(a):
    f = GUIDES / f'{a["k"]}.md'
    return f if f.exists() else None

def _slug(t): return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')

def _inline(t):
    t = e(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\[\[([^\]]+)\]\]', r'<kbd>\1</kbd>', t)                       # [[Ctrl]] → a key
    t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" loading="lazy">', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![*\w])\*([^*]+)\*(?!\w)', r'<em>\1</em>', t)
    return t

def guide_md(text):
    """A small Markdown subset (see src/guides/README.md). Returns (front matter, html, contents [(id, title)])."""
    meta, lines = {}, text.replace('\r\n', '\n').split('\n')
    if lines and lines[0].strip() == '---':
        end = lines.index('---', 1)
        for l in lines[1:end]:
            if ':' in l: k, v = l.split(':', 1); meta[k.strip()] = v.strip()
        lines = lines[end + 1:]
    out, toc, i, para = [], [], 0, []
    def flush():
        if para: out.append(f'<p>{_inline(" ".join(para))}</p>'); para.clear()
    while i < len(lines):
        l = lines[i]; st = l.strip()
        if not st: flush(); i += 1; continue
        if st.startswith('```'):
            flush(); j = i + 1; code = []
            while j < len(lines) and not lines[j].strip().startswith('```'): code.append(lines[j]); j += 1
            out.append(f'<pre><code>{e(chr(10).join(code), quote=False)}</code></pre>'); i = j + 1; continue
        m = re.match(r'(#{1,3})\s+(.*)', st)
        if m:
            flush(); lvl, t = len(m.group(1)), m.group(2)
            if lvl == 1: meta.setdefault('title', t); i += 1; continue           # the page builds its own title
            hid = _slug(t)
            if lvl == 2: toc.append((hid, t))
            out.append(f'<h{lvl} id="{hid}">{_inline(t)}</h{lvl}>'); i += 1; continue
        m = re.match(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)$', st)
        if m:
            flush(); cap = f'<figcaption>{_inline(m.group(3))}</figcaption>' if m.group(3) else ''
            out.append(f'<figure><img src="{m.group(2)}" alt="{e(m.group(1))}"{img_dims(GUIDE_DIR[0] / m.group(2))} loading="lazy" decoding="async">{cap}</figure>'); i += 1; continue
        if st.startswith('|'):                                                    # | a | b | table, first row = headings
            flush(); rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells): rows.append(cells)
                i += 1
            head = ''.join(f'<th>{_inline(c)}</th>' for c in rows[0])
            body_rows = ''.join('<tr>' + ''.join(f'<td>{_inline(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
            out.append(f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{body_rows}</tbody></table></div>'); continue
        if st.startswith('>'):
            flush(); q = []
            while i < len(lines) and lines[i].strip().startswith('>'): q.append(lines[i].strip()[1:].strip()); i += 1
            out.append(f'<aside class="tip"><p>{_inline(" ".join(q))}</p></aside>'); continue
        if re.match(r'(\d+\.|[-*])\s+', st):
            flush(); ordered = st[0].isdigit(); items = []
            while i < len(lines) and re.match(r'\s*(\d+\.|[-*])\s+', lines[i]):
                items.append(re.sub(r'^\s*(\d+\.|[-*])\s+', '', lines[i])); i += 1
                while i < len(lines) and lines[i].startswith('   ') and lines[i].strip():   # wrapped lines
                    items[-1] += ' ' + lines[i].strip(); i += 1
            tag = 'ol class="steps-list"' if ordered else 'ul'
            out.append(f'<{tag}>' + ''.join(f'<li>{_inline(x)}</li>' for x in items) + f'</{tag.split()[0]}>'); continue
        para.append(st); i += 1
    flush()
    return meta, '\n'.join(out), toc

def guide(a):
    GUIDE_DIR[0] = ROOT / a['k'] / 'guide'
    meta, body_html, toc = guide_md(guide_src(a).read_text())
    nav = ''.join(f'<li><a href="#{h}">{t}</a></li>' for h, t in toc)
    up = f'<p class="updated">Last updated {e(meta["updated"])}</p>' if meta.get('updated') else ''
    intro = f'<p class="lead">{_inline(meta["intro"])}</p>' if meta.get('intro') else ''
    pdf = f'<a class="btn ghost" href="/{a["k"]}/guide/{guide_pdf_name(a)}" download>Download PDF</a>'   # made by src/site/guide_pdf.py
    open_btn = f'<div class="acts">{main_button(a) if a.get("open") or a.get("dl") else ""}{pdf}</div>'
    body = f'''<section class="doc wrap gdoc">
<a class="backlink" href="/{a['k']}/"><span>←</span> {a['name']}</a>
<p class="over" style="margin-top:22px">User guide</p>
<div class="dname">{lockup(a)}<span class="sr">{a['name']}</span></div>
<h1 class="words">{words(meta.get('title', 'How to use ' + a['name']))}</h1>{up}
{intro}{open_btn}
<div class="guide">
<nav class="toc" aria-label="In this guide"><details open><summary>In this guide</summary><ol>{nav}</ol></details></nav>
<article class="prose gbody">{body_html}</article>
</div>
</section>'''
    art = {'@context': 'https://schema.org', '@type': 'TechArticle', 'headline': meta.get('title', 'How to use ' + a['name']),
           'description': meta.get('intro', ''), 'url': f"https://{DOMAIN}/{a['k']}/guide/", 'inLanguage': 'en',
           'image': f"https://{DOMAIN}/assets/og/{a['k']}-guide.jpg", 'author': {'@id': ORG_ID}, 'publisher': {'@id': ORG_ID},
           'about': {'@id': f"https://{DOMAIN}/{a['k']}/#app"}, 'isPartOf': {'@id': f'https://{DOMAIN}/#website'}}
    return page(f"How to Use {a['name']}: User Guide (Web and PDF)", meta.get('intro', f"How to use {a['name']}."), body, f"/{a['k']}/guide/", a['k'], 'is-detail is-guide', a['colD'],
                ld=(crumbs(('Home', '/'), ('Products', '/products/'), (a['name'], f"/{a['k']}/"), ('User guide', f"/{a['k']}/guide/")), art))

def main_button(a):
    """Open the web app, or (for apps you download, via `dl`) download it."""
    if a.get('dl'): return f'<a class="btn" href="{a["dl"][1]}">{a["dl"][0]} <span class="arr">→</span></a>'
    return f'<a class="btn" href="{a["open"]}"{new_tab(a["open"])}>Open {a["name"]} <span class="arr">→</span></a>'

def guide_pdf_name(a):
    """Every guide also comes as a PDF: /<key>/guide/<Name>-User-Guide.pdf (see src/site/guide_pdf.py)."""
    return f'{a["name"]}-User-Guide.pdf'

def guide_button(a):
    return f'<a class="btn ghost" href="/{a["k"]}/guide/">User guide</a>' if guide_src(a) else ''

def actions(a):
    if a['svc']:
        return (f'<a class="btn" href="mailto:{EMAIL}?subject={a["name"]}%20project">Start a project <span class="arr">→</span></a>'
                f'<a class="btn ghost" href="{WHATSAPP}" target="_blank" rel="noopener">WhatsApp us</a><a class="btn ghost" href="/services/">Other services</a><span class="plat">{a["platform"]}</span>')
    if a['learn']:
        return f'<a class="btn" href="{a["site"][1]}"{new_tab(a["site"][1])}>{a["site"][0]} <span class="arr">→</span></a>{extra_buttons(a)}{guide_button(a)}<span class="plat">{a["platform"]}</span>'
    if a.get('open') or a.get('dl'):
        hint = f'<p class="hint" style="flex:0 0 100%;font-size:14px;color:var(--muted);margin:2px 0 0"><span style="display:block;max-width:52ch">{hint_html(a)}</span></p>' if a.get('hint') else ''
        return f'{main_button(a)}{extra_buttons(a)}{guide_button(a)}<span class="plat">{a["platform"]}</span>{hint}'
    return (f'<a class="btn" aria-disabled="true" role="link">Download · coming soon</a>'
            f'<a class="btn ghost" href="mailto:{EMAIL}?subject={a["name"]}">Tell me when it’s out</a>{guide_button(a)}<span class="plat">{a["platform"]}</span>')

# the screenshot viewer: one per page; site.js steps through every screenshot on the page
SHOTBOX = ('<dialog class="shotbox" aria-label="Screenshots"><button class="sb-close" type="button" aria-label="Close">×</button>'
           '<div class="sb-stage"><img alt="">'
           '<button class="sb-nav sb-prev" type="button" aria-label="Previous screenshot"><span aria-hidden="true">←</span></button>'
           '<button class="sb-nav sb-next" type="button" aria-label="Next screenshot"><span aria-hidden="true">→</span></button></div>'
           '<p><span class="sb-cap"></span><span class="sb-count"></span></p></dialog>')

GUIDE_DIR = [ROOT]
def img_dims(f):
    """width/height attributes for a picture in the repo, so the browser keeps its space before it loads."""
    import struct
    try: b = Path(f).read_bytes()[:65536]
    except OSError: return ''
    w = h = None
    if b[:8] == b'\x89PNG\r\n\x1a\n': w, h = struct.unpack('>II', b[16:24])
    elif b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        c = b[12:16]
        if c == b'VP8X': w, h = 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
        elif c == b'VP8 ': w, h = struct.unpack('<HH', b[26:30]); w, h = w & 0x3fff, h & 0x3fff
        elif c == b'VP8L': v = int.from_bytes(b[21:25], 'little'); w, h = (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
    elif b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF: break
            m, ln = b[i + 1], struct.unpack('>H', b[i + 2:i + 4])[0]
            if m in (0xC0, 0xC1, 0xC2): h, w = struct.unpack('>HH', b[i + 5:i + 9]); break
            i += 2 + ln
    return f' width="{w}" height="{h}"' if w and h else ''

def thing_ld(a):
    """What the page is about: an app (SoftwareApplication) or a service (Service). No ratings: we have none to show."""
    url = f"https://{DOMAIN}/{a['k']}/"
    if a['svc']:
        return {'@context': 'https://schema.org', '@type': 'Service', '@id': url + '#service', 'name': a['name'], 'url': url,
                'serviceType': KIND.get(a['k'], ''), 'description': a.get('plain') or a['about'], 'provider': {'@id': ORG_ID},
                'areaServed': 'Worldwide', 'image': f"https://{DOMAIN}/assets/og/{a['k']}.jpg"}
    if a['learn']:
        return {'@context': 'https://schema.org', '@type': 'EducationalOrganization', '@id': url + '#app', 'name': a['name'], 'url': url,
                'description': a['about'], 'parentOrganization': {'@id': ORG_ID}, 'sameAs': [a['site'][1]]}
    web = bool(a.get('open'))
    t = {'@context': 'https://schema.org', '@type': 'WebApplication' if web else 'SoftwareApplication', '@id': url + '#app',
         'name': a['name'], 'url': url, 'description': a.get('plain') or a['about'],
         'applicationCategory': {'staple': 'BusinessApplication', 'grade': 'EducationalApplication', 'flix': 'MultimediaApplication'}.get(a['k'], 'UtilitiesApplication'),
         'operatingSystem': 'Any (web browser)' if web else 'Windows',
         'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'description': 'Free. Pay what you feel.'},
         'publisher': {'@id': ORG_ID}, 'image': f"https://{DOMAIN}/assets/og/{a['k']}.jpg",
         'screenshot': [f"https://{DOMAIN}/{a['k']}/guide/img/{f}" for f, _ in a.get('shots', [])]}
    if a.get('dl'): t['downloadUrl'] = a['dl'][1]
    if a.get('facts'):
        v = dict(a['facts']).get('Version')
        if v: t['softwareVersion'] = v
    t['featureList'] = [f'{x}: {re.sub(r"<[^>]+>", "", y)}' for x, y in a['feats']]
    return t

def faq_ld(qs):
    if not qs: return None
    strip = lambda x: re.sub(r'<[^>]+>', '', x)
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip(ans)}} for q, ans in qs]}

def facts_sec(a):
    """'At a glance': plain facts (price, platform, version, size, privacy) that people and search engines can quote."""
    if not a.get('facts'): return ''
    rows = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in a['facts'])
    return f'<section class="sec factsec"><div class="wrap"><p class="over">At a glance</p><dl class="facts" data-reveal>{rows}</dl></div></section>'

def faq_sec(qs, over='Questions'):
    if not qs: return ''
    items = ''.join(f'<details class="qa"><summary><span>{q}</span><i aria-hidden="true"></i></summary><p>{ans}</p></details>' for q, ans in qs)
    return f'<section class="sec faqsec"><div class="wrap"><p class="over">{over}</p><div class="qas" data-reveal>{items}</div></div></section>'

def plain_sec(a):
    """'In plain English' (what it is, and when it's handy) plus screenshots taken from the user guide."""
    out = ''
    if a.get('plain'):
        good = ''.join(f'<li>{g}</li>' for g in a.get('good', []))
        good = f'<div class="good" data-reveal><h3>Handy when</h3><ul>{good}</ul></div>' if good else ''
        out += f'<section class="sec plainsec"><div class="wrap"><p class="over">In plain English</p><div class="plaingrid"><p class="plain" data-reveal>{a["plain"]}</p>{good}</div></div></section>'
    if a.get('shots'):
        figs = ''.join(f'<figure data-reveal style="--i:{i}"><button class="shot" type="button" aria-label="Show larger: {c}">'
                       f'<img src="/{a["k"]}/guide/img/{f}" alt="{c}" loading="lazy" decoding="async"></button><figcaption>{c}</figcaption></figure>'
                       for i, (f, c) in enumerate(a['shots']))
        out += (f'<section class="sec shotsec"><div class="wrap"><p class="over">See it</p><div class="shots" style="--sbg:{a.get('shotbg', '#FFFFFF')}">{figs}</div>'
                + SHOTBOX + '</div></section>')
    return out

def parts_sec(a):
    """JustKnow: one row per part (My Rough Page, LMS, games) with screenshots; tap a picture to enlarge."""
    if not a.get('parts'): return ''
    rows = ''
    for i, pt in enumerate(a['parts']):
        figs = ''.join(f'<figure><button class="shot" type="button" aria-label="Show larger: {c}"><img src="{f if f.startswith('/') else f'/{a["k"]}/img/{f}'}" alt="{c}" loading="lazy" decoding="async"></button><figcaption>{c}</figcaption></figure>'
                       for f, c in pt['shots'])
        lis = ''.join(f'<li>{x}</li>' for x in pt['pts'])
        btns = ''.join(f'<a class="btn{"" if j == 0 else " ghost"}" href="{h}"{new_tab(h)}>{l}{" <span class=arr>→</span>" if j == 0 else ""}</a>' for j, (l, h) in enumerate(pt['links']))
        rows += (f'<article class="part{" flip" if i % 2 else ""}" data-reveal><div class="ptext"><p class="over">{pt["kind"]}</p><h2>{pt["t"]}</h2>'
                 f'<p class="plain">{pt["p"]}</p><ul class="pts">{lis}</ul><div class="acts">{btns}</div></div>'
                 + (f'<div class="pshots n{len(pt["shots"])}">{figs}</div></article>' if figs else
                    f'<a class="siteframe" href="{pt["links"][0][1]}"{new_tab(pt["links"][0][1])} aria-label="Visit {pt["t"]}"><span class="sf-bar"><i></i><i></i><i></i><span>{pt["links"][0][1].split("//")[-1].rstrip("/")}</span></span>'
                    f'<span class="sf-body"><span class="over">{pt["kind"]}</span><span class="sf-name">{pt["t"]}</span><span class="sf-go">Visit the site <span class="arr">→</span></span></span></a></article>'))
    return (f'<section class="sec partsec" id="work"><div class="wrap"><p class="over">{a.get("parts_over", "What we make")}</p>{rows}'
            + SHOTBOX + '</div></section>')

def sections(a):
    feats = ''.join(f'<div data-reveal style="--i:{i}"><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(a['feats']))
    what = 'What’s inside' if a['learn'] else 'What’s included' if a['svc'] else 'What it does'
    out = f'<section class="sec"><div class="wrap"><p class="over">{what}</p><div class="feats">{feats}</div></div></section>'
    if a['svc']: return out + steps_sec() + PRICE_SERVICE
    return out if a['learn'] else out + PRICE_PRODUCT

def all_cards(cur):
    """Every product and service at the foot of an app page; the one you're on is marked."""
    out, i = '', 0
    for g, G in GROUPS.items():
        cs = ''
        for a in G['items']:
            c = card(a, i); i += 1
            if a is cur:
                c = c.replace('class="pc"', 'class="pc here" aria-current="page"', 1).replace('Open <span class="arr">→</span>', 'You’re here')
            cs += c
        out += (f'<div class="grp"><a class="ghead" href="/{g}/"><span class="gt">{G["title"]}<span class="dot">.</span></span>'
                f'<span class="gs">{G["h"]} <span class="all">See all <span class="arr">→</span></span></span></a><div class="cards dealt r{len(G["items"])}" style="--n:{len(G["items"])};--mx:{max(len(x['items']) for x in GROUPS.values())}">{cs}</div></div>')
    return f'<section class="sec allsec"><div class="wrap"><p class="over">Everything made by Paradox</p><div style="margin-top:18px">{out}</div></div></section>'

def local_strip(a):
    """Apps that come as an HTML version: runs in the browser, stays local, any desktop system."""
    if not a.get('local'): return ''
    t, note = a['local']
    return (f'<div class="localbar" style="--c:{a["colD"]}"><p class="lb-t">{t}</p><p class="lb-h">'
            f'<span>Runs in your browser</span><span>Stays on your computer</span><span>Windows · Mac · Linux</span></p>'
            f'<p class="lb-n">{note}</p></div>')

def app(a):
    g = 'services' if a['svc'] else 'products'
    body = f'''<section class="dhero"><div class="wrap dgrid">
<div class="dcopy">
<a class="backlink" href="/{g}/" data-mback><span>←</span> All {g}</a>
<p class="over kind">{a['kind']}</p>
<div class="dname">{lockup(a)}<span class="sr">{a['name']}</span></div>
<h1 class="words">{words(a['line'])}</h1>
<p class="brandline">Just what you need.</p>
<p class="lead" style="margin-top:18px">{a['about']}</p>
<div class="acts">{actions(a)}</div>
{local_strip(a)}
</div>
<div class="bigcard" aria-hidden="true" style="--c:{a['colD']}"><span class="face">{corner(a, 'tl')}{corner(a)}<img class="ic" src="/assets/img/just{a['k']}-icon.svg" alt="">{lockup(a)}<span class="glare"></span></span></div>
</div></section>
{plain_sec(a)}
{sections(a)}
{parts_sec(a)}
{facts_sec(a)}{faq_sec(a.get('faq') or (SERVICE_FAQ if a['svc'] else []), 'Questions')}
{all_cards(a)}'''
    g = 'services' if a['svc'] else 'products'
    title, desc = a.get('seo', (f"{a['name']} · {a['line']}", f"{a['name']}: {a['short']} Made by Paradox."))
    return page(title, desc, body, f"/{a['k']}/", a['k'], 'is-detail', a['colD'],
                ld=(crumbs(('Home', '/'), (GROUPS[g]['title'], f'/{g}/'), (a['name'], f"/{a['k']}/")), thing_ld(a), faq_ld(a.get('faq') or (SERVICE_FAQ if a['svc'] else None))))

# ---------- plain pages (footer links) ----------
def doc(path, over, title, inner, desc, updated=False):
    up = f'<p class="updated">Last updated {UPDATED}</p>' if updated else ''
    body = f'''<section class="doc wrap">
<a class="backlink" href="/"><span>←</span> Home</a>
<p class="over" style="margin-top:22px">{over}</p>
<h1 class="words">{words(title)}<span class="dot">.</span></h1>{up}
<div class="prose">{inner}</div>
</section>'''
    return page(f'{title} · Made by Paradox', desc, body, path, bodycls='is-page', ld=(crumbs(('Home', '/'), (title, path)),))

def about():
    prods = ', '.join(a['name'] for a in APPS + LEARN); svcs = ', '.join(a['name'] for a in SERVICES)
    return doc('/about/', 'About', 'About', f'''
<p class="lead">{LINE_EASIER} {LINE_HATE}</p>
<p>We also make small apps that each do one job properly, work made to order, and online classes.</p>
<p>{LOCAL_NOTE} No installing, nothing uploaded: your files stay with you.</p>
<h2>What we make</h2>
<p><strong>Products</strong> are apps and classes you use yourself: {prods}. <a href="/products/">See the products</a>.</p>
<p><strong>Services</strong> are things we make for you: {svcs}. Websites, custom apps and tools, documents and decks, spreadsheets and dashboards. <a href="/services/">See the services</a>.</p>
<h2>Why</h2>
<p>{WHY_P}</p>
<h2>How we price</h2>
<p>Pay what you feel. There’s no price list: you pay what something is worth to you, even if that’s the bare minimum. Don’t like it? Pay nothing and keep it anyway. For services, the only exception is anything we buy in your name, like a domain or paid hosting, which is paid at cost and agreed before we buy it.</p>
<h2>Say hello</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a> or use the <a href="/contact/">contact page</a>.</p>''',
        'About Made by Paradox: custom apps and AI workflows built around your business, plus small apps, made-to-order work and online classes.')

def contact():
    body = f'''<p class="lead">Email us or send a WhatsApp message, whichever suits you. We read everything.</p>
</div>
<div class="ctcards">
<a class="ctcard" href="mailto:{EMAIL}"><p class="over">Email</p><h2>{EMAIL.replace("@", "@<wbr>")}</h2><p>Questions, feedback on an app, or just hello.</p><span class="go">Write to us →</span></a>
<a class="ctcard wa" href="{WHATSAPP}" target="_blank" rel="noopener"><p class="over">WhatsApp</p><h2>Chat with us</h2><p>Quick questions, or send a photo or file of what you need. On a computer? Scan the code with your phone.</p><img class="qr" src="/assets/img/whatsapp-qr.webp" alt="Chat on WhatsApp: QR code that opens a chat with Made by Paradox" width="170" height="208"><span class="go">Open WhatsApp →</span></a>
<a class="ctcard" href="mailto:{EMAIL}?subject=New%20project"><p class="over">Start a project</p><h2>Tell us what you need</h2><p>A website, an app or tool, a document or deck, or help with your numbers.</p><span class="go">Start a project →</span></a>
</div>
<div class="prose">
<h2>What helps in a project email</h2>
<ul><li>What you need, in a sentence or two. (The same goes for a WhatsApp message.)</li><li>When you need it by.</li><li>Anything you already have: examples you like, files, a domain name.</li></ul>
<p>Then we send back a short plan. You pay what you feel when it’s done, or nothing if you don’t like it. <a href="/services/">How services work</a>.</p>'''
    return doc('/contact/', 'Contact', 'Contact', body, f'Contact Made by Paradox by email at {EMAIL} or on WhatsApp: questions about our apps, or a website, app, document or dashboard you need made.')

def privacy():
    return doc('/privacy/', 'Legal', 'Privacy Policy', f'''
<p class="lead">Short version: this website doesn’t use cookies, analytics, ads or trackers, and it doesn’t collect personal information about you.</p>
<h2>Who we are</h2>
<p>madebyparadox.com is run by Made by Paradox. You can reach us at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>What this website collects</h2>
<p>Nothing that identifies you. There are no sign-ups, forms, cookies, analytics or advertising on this site, and no fonts or scripts are loaded from other companies.</p>
<p>While a tab is open, the site keeps two small notes in your browser’s session storage: the last card you opened and your scroll position, so Back returns you to the same place. They never leave your device, and your browser deletes them when you close the tab. You can also clear them under <strong>Cookie settings</strong> at the bottom of any page.</p>
<h2>When you message us on WhatsApp</h2>
<p>The WhatsApp links and QR code on this site open a chat with our WhatsApp Business account. Nothing is sent until you send a message. If you do, we receive your phone number, your WhatsApp name and whatever you send, and use them only to reply and, for a project, to do the work you asked for. WhatsApp is run by Meta, so its own terms and <a href="https://www.whatsapp.com/legal/privacy-policy">privacy policy</a> apply to the chat. Ask us any time to delete the conversation on our side and we will.</p>
<h2>Hosting</h2>
<p>The website is hosted by GitHub Pages. Like most web hosts, GitHub may record technical information such as your IP address when your browser asks for a page, to keep the service running and secure. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub’s privacy statement</a>.</p>
<h2>When you email us</h2>
<p>If you write to us, we receive your email address and whatever you choose to send. We use it only to reply and, for a project, to do the work you asked for. We don’t sell it, share it for marketing, or add you to a mailing list. Our email is hosted by Zoho Mail. Ask us any time to delete your emails and we will, unless we must keep something for a legal reason.</p>
<h2>Our apps</h2>
<p>Each app explains its own privacy. JustStaple runs entirely in your browser: your files never leave your computer (<a href="/staple/app/privacy.html">JustStaple privacy</a>). JustFlix, in your browser or as a Windows app, never uploads your videos; to show posters, ratings and subtitles it looks titles up by name on free public catalogues (Cinemeta, Wikidata and, when you ask, OpenSubtitles), straight from your browser (<a href="/flix/guide/#privacy">JustFlix privacy</a>). JustGrade, in your browser, reads every answer sheet on your own computer and uploads nothing; it keeps your last batch (results, corrections and sheet images) in your browser’s own storage on your device so you can come back to it, until your next batch, after 30 days, or when you press <b>Forget</b> (<a href="/grade/guide/">JustGrade guide</a>). JustKnow’s classes live on My Rough Page, a separate site with its own policy.</p>
<h2>Links to other sites</h2>
<p>Some links take you to other websites. Their own privacy policies apply there.</p>
<h2>Children</h2>
<p>This website doesn’t knowingly collect information from anyone, including children.</p>
<h2>Changes</h2>
<p>If this policy changes, we’ll update this page and the date at the top.</p>
<h2>Questions</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>''',
        'How Made by Paradox handles privacy: no cookies, analytics, ads or trackers.', updated=True)

def terms():
    return doc('/terms/', 'Legal', 'Terms of Use', f'''
<p class="lead">By using madebyparadox.com and the apps on it, you agree to these terms. They’re written to be read.</p>
<h2>Using the website</h2>
<p>You’re welcome to browse, link to and share pages from this site. Please don’t try to break it, overload it, or use it for anything unlawful.</p>
<h2>Our apps</h2>
<p>Our apps are free to use. If one helps you, you can pay what you feel, but you never have to. They’re provided as they are: we work hard to make them reliable, but we can’t promise they’ll be free of mistakes or suit every purpose. Keep your own copies of anything important before you change it with an app.</p>
<h2>Services</h2>
<p>When you ask us to make something, we agree the details with you in writing (usually by email) before we start: what we’ll make, by when, and anything we need to buy in your name. You pay what you feel when it’s done, or nothing if you don’t like it. Things bought in your name, like a domain or paid hosting, are paid at cost and agreed before we buy them. Once you have paid for or chosen to keep the work, it’s yours to use.</p>
<h2>Classes</h2>
<p>JustKnow’s classes are on My Rough Page, which has its own terms.</p>
<h2>What belongs to whom</h2>
<p>The website’s text, design, logos and app names belong to Made by Paradox. See <a href="/disclaimer/">Disclaimer &amp; Copyright</a>. What you make with our apps belongs to you.</p>
<h2>Other websites</h2>
<p>We link to some other sites. We’re not responsible for their content or how they work.</p>
<h2>Liability</h2>
<p>As far as the law allows, Made by Paradox isn’t liable for any loss or damage that comes from using this website or the apps on it. Nothing in these terms limits rights you have that the law doesn’t allow us to limit.</p>
<h2>Changes</h2>
<p>We may update these terms. The date at the top shows the latest version.</p>
<h2>Questions</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>''',
        'Terms of use for madebyparadox.com and Made by Paradox apps.', updated=True)

def disclaimer():
    return doc('/disclaimer/', 'Legal', 'Disclaimer & Copyright', f'''
<h2>Disclaimer</h2>
<p>The information on this website is for general purposes. We keep it accurate and up to date as best we can, but we make no promises that it’s complete or current.</p>
<p>Our apps are provided as they are, without guarantees. Use them sensibly and keep backups of your files. Classes and learning materials are there to help you learn; they’re not a substitute for your school, teacher or exam board.</p>
<h2>Copyright</h2>
<p>© 2026 Made by Paradox. All rights reserved. The text, design, logos (including MADE BY PARADOX and the twisted X), app names (JustStaple, JustGrade, JustFlix, JustKnow, JustForge, JustCraft, JustDraft, JustFigure) and app icons on this site belong to Made by Paradox. Please don’t copy or reuse them without asking. You’re welcome to link to any page.</p>
<h2>Fonts and open-source parts</h2>
<p>The site uses the Chakra Petch, Inter and JetBrains Mono typefaces under the SIL Open Font License. Our apps credit the open-source libraries they use on their own credits pages, for example <a href="/staple/app/credits.html">JustStaple’s credits</a>.</p>
<h2>Spotted something?</h2>
<p>If you think something here is wrong, or uses your work without credit, write to <a href="mailto:{EMAIL}">{EMAIL}</a> and we’ll look at it quickly.</p>''',
        'Disclaimer and copyright for madebyparadox.com: who owns the apps, logos and text, how the apps are provided, and how to report a problem.', updated=True)

def site_map():
    li = lambda items: ''.join(f'<li><a href="{u}"{new_tab(u)}>{t}</a></li>' for t, u in items)
    cols = [('Made by Paradox', [('Home', '/'), ('Products', '/products/'), ('Services', '/services/'), ('About', '/about/'), ('Contact', '/contact/')]),
            ('Products', [(a['name'], f'/{a["k"]}/') for a in APPS + LEARN] + [('Open JustStaple', '/staple/app/'), ('Open JustFlix', '/flix/app/')]),
            ('Services', [(a['name'], f'/{a["k"]}/') for a in SERVICES]),
            *([('User guides', [(f'{a["name"]} guide', f'/{a["k"]}/guide/') for a in ALLM if guide_src(a) or (ROOT / a['k'] / 'guide' / 'index.html').exists()]
                               + [(f'{a["name"]} guide (PDF)', f'/{a["k"]}/guide/{guide_pdf_name(a)}') for a in ALLM if guide_src(a) or (ROOT / a['k'] / 'guide' / 'index.html').exists()])]
               if any(guide_src(a) or (ROOT / a['k'] / 'guide' / 'index.html').exists() for a in ALLM) else []),
            ('The small print', [(t, u) for t, u in FOOTER_LINKS if u not in ('/about/', '/contact/', '/site-map/')])]
    inner = '</div><div class="smap">' + ''.join(f'<div><h2>{h}</h2><ul>{li(it)}</ul></div>' for h, it in cols) + '</div><div>'
    return doc('/site-map/', 'Site map', 'Site map', inner, 'Every page on madebyparadox.com: products, services, user guides with PDFs, and the about, contact and legal pages.')

def notfound():
    body = '''<section class="doc wrap"><p class="over">404</p><h1 class="words">Nothing here<span class="dot">.</span></h1>
<div class="prose"><p class="lead">That page doesn’t exist, or it moved.</p><div class="acts"><a class="btn" href="/">Go home <span class="arr">→</span></a><a class="btn ghost" href="/site-map/">Site map</a></div></div></section>'''
    return page('Not found · Made by Paradox', 'Page not found.', body, '/404.html', bodycls='is-page')

# ---------- write everything ----------
def write(rel, s):
    path = os.path.join(OUT, rel); os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w').write(s)

IMG = OUT + '/assets/img/'
os.makedirs(IMG, exist_ok=True)
def recolour(src, dst, pairs):
    t = open(IMG_SRC + src).read()
    for a, b in pairs: t = t.replace(a, b)
    open(IMG + dst, 'w').write(t)
for a in APPS + SERVICES + LEARN:
    k, cl, cd = a['k'], a['col'], a['colD']
    recolour('paradox-wordmark.svg', f'paradox-wordmark-{k}.svg', [('#FF5B1F', cl)])
    recolour('paradox-wordmark-reverse.svg', f'paradox-wordmark-{k}-reverse.svg', [('#FF5B1F', cd)])
    recolour('paradox-mark.svg', f'paradox-mark-{k}.svg', [('#FF5B1F', cl)])
    recolour('by-paradox.svg', f'by-paradox-{k}.svg', [('#C2410C', cl), ('#FF5B1F', cl)])
    recolour('by-paradox-reverse.svg', f'by-paradox-{k}-reverse.svg', [('#FF8A5C', cd), ('#FF5B1F', cd)])

PAGES = {'index.html': home(), '404.html': notfound(), 'about/index.html': about(), 'contact/index.html': contact(),
         'privacy/index.html': privacy(), 'terms/index.html': terms(), 'disclaimer/index.html': disclaimer(),
         'site-map/index.html': site_map()}
for g in GROUPS: PAGES[f'{g}/index.html'] = group(g)
for a in ALLM: PAGES[f'{a["k"]}/index.html'] = app(a)
for a in ALLM:
    if guide_src(a): PAGES[f'{a["k"]}/guide/index.html'] = guide(a)
for rel, s in PAGES.items(): write(rel, s)
write('assets/site.css', SITE_CSS)
write('assets/site.js', SITE_JS)
urls = sorted('/' + r[:-len('index.html')] for r in PAGES if r.endswith('index.html'))
LASTMOD = ROOT / 'src/site/lastmod.json'          # {path: [content hash, date it last changed]}; only a real build updates it
lm = json.loads(LASTMOD.read_text()) if LASTMOD.exists() else {}
if OUT == str(ROOT):
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    for u in urls:
        if lm.get(u, [None])[0] != BODY_HASH[u]: lm[u] = [BODY_HASH[u], today]
    lm = {u: lm[u] for u in urls}
    LASTMOD.write_text(json.dumps(lm, indent=1, sort_keys=True) + '\n')
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'<url><loc>https://{DOMAIN}{u}</loc>' + (f'<lastmod>{lm[u][1]}</lastmod>' if u in lm else '') + '</url>\n' for u in urls) + '</urlset>\n')
write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n')
write('CNAME', DOMAIN + '\n')
write('.nojekyll', '')
print('built', len(PAGES), 'pages')
