---
title: How to use JustFlix
intro: This guide covers JustFlix 1.2.9. Turn the films, series and home videos on your PC into a proper library, with posters, ratings, episodes and a player that plays just about anything. Everything stays on your PC.
updated: 14 December 2026
---

## Get JustFlix
JustFlix runs on Windows 10 and 11, or in Chrome or Edge on any computer. Pick the version that suits you. They look and work the same.

| Version | What you get |
|---|---|
| **Installer** (recommended) | [JustFlix-1.2.9-Setup.exe](https://github.com/Paradox-Hub12/madebyparadox/releases/download/justflix-v1.2.9/JustFlix-1.2.9-Setup.exe), 141 MB. Adds JustFlix to the Start menu and the desktop, and opens fastest. |
| **Portable** | [JustFlix-1.2.9-Portable.exe](https://github.com/Paradox-Hub12/madebyparadox/releases/download/justflix-v1.2.9/JustFlix-1.2.9-Portable.exe), 137 MB. One file, no install. Put it anywhere, even on a USB stick, and double-click it. |
| **In your browser** | [Open JustFlix](https://madebyparadox.com/flix/app/). Nothing to download, on Windows, Mac or Linux. Plays fewer formats than the Windows app, because it uses the browser's own player. |
| **HTML file** | [JustFlix.html](https://madebyparadox.com/flix/download/JustFlix.html), 0.4 MB. The browser version as one file to keep. Opens in Edge or Chrome, even offline. |

### Install it
1. Download **JustFlix-1.2.9-Setup.exe** and open it.
2. If Windows says *Windows protected your PC*, click `More info`, then `Run anyway`. JustFlix isn't signed with a paid certificate yet, so Windows doesn't recognise it.
3. It installs in a few seconds and opens. No admin password needed.

> **Updating:** download the new version and run it. Your library, watch progress and settings stay as they are. They're kept in your Windows user profile (`%APPDATA%\JustFlix`), not next to the app.

### Use it in your browser
1. Open [madebyparadox.com/flix/app](https://madebyparadox.com/flix/app/) in **Chrome** or **Edge**.
2. Add your folders. The browser asks once whether JustFlix may see each folder; click `View files`.
3. To keep it like an app, with its own icon and window, click `Install JustFlix` (on the welcome screen or in **Settings**), or the install icon in the address bar. It opens even without internet.

> **Good to know:** in the browser, your library is kept by that browser on that computer. Next time you open it, the bar under the menu may say your folders need permission: click `Reconnect`, then `Allow`. Files with Dolby, DTS or some HEVC video play only in the Windows app, or click `Open in VLC / default player`.

To remove JustFlix, go to **Settings → Apps** in Windows and uninstall it. Your library data stays in `%APPDATA%\JustFlix` in case you come back. Delete that folder too if you want it gone.

## Add your folders
The first time you open JustFlix, it asks for the folders that hold your videos.

![The welcome screen with the folder buttons](img/welcome.webp "Pick the kind of folder you have")

1. Click the button that fits your folder (the list below says which).
2. Pick the folder. JustFlix reads it and every folder inside it.
3. Titles appear as they're found. Posters, ratings and details download in the background.

- `Choose a media folder`: films and series mixed together. JustFlix sorts them out.
- `Movies-only folder` or `Series-only folder`: if you keep them apart, this makes matching more accurate.
- `My videos folder`: home videos, YouTube downloads, recordings. See **My Videos** below.

Add as many folders as you like, from any drive. Manage them later in `Library`.

> **Tip:** Keep JustFlix open the first time until the bar under the menu shows **Pending 0**. After that, it opens instantly, even offline.

## Find your way around
![The Home page](img/home.webp "Home: the newest title up top, then Continue Watching, New episodes out and more")

- **Home** shows the newest title in a big banner (it changes every few seconds), then rows: *Continue Watching*, *New episodes out*, *Movies*, *Series*, *Top Rated on IMDb*, *Collections*, *Browse by language* and more.
- **Movies**, **Series**, **My Videos** and **Watchlist** at the top show everything in a grid.
- **Search** looks through titles and file names across the whole library. Press [[/]] to jump to it.
- Use the filters in a grid: language, genre, sort order, and quick buttons such as `Unwatched`, `Under 2 h`, `Rated 7+` and `4K`.
- `Surprise me` picks something for you.
- `Card size` makes the posters bigger or smaller.
- The arrow keys move between cards. [[Enter]] opens one.

![The Movies page with filters](img/movies.webp "Filter by language and genre, sort, or narrow it down with the quick buttons")

Rest the mouse on a card and it grows into a preview with the year, rating, genres and a `Play` button.

![A card expanded into a preview](img/hover.webp "Hover previews: turn them off in Settings if you prefer")

## Look at a title
Click a card to see everything about it.

![The details of a film](img/title.webp "Ratings, synopsis, cast, files and the main buttons")

- **IMDb** and **Rotten Tomatoes** scores, when they exist. Not every title has them. If one's missing, it says so rather than guessing.
- `Play` starts it, or carries on from where you stopped.
- `+ Watchlist` saves it for later.
- `Find trailer` opens the trailer on YouTube.
- `Other player` opens the file in your default video player, such as VLC.
- `Mark watched` ticks it off without playing it.
- **Files on this PC** lists the video files, their quality, and `Show in folder`.

### Series and episodes
A series shows its seasons and episodes. Each one has its own `Play` button, and you can mark a whole season watched. JustFlix also tells you when a new episode has come out that isn't in your library yet, and which episodes are missing.

![A series with its episodes](img/series.webp "Ratings, new episodes out, a missing episode, and where you stopped")

## Fix a wrong match
JustFlix matches titles by their file names. Messy names sometimes match the wrong film.

1. Open the title and click `Fix match`.
2. Search for the right name, and add the year if there are several.
3. Click the right poster. The card changes straight away, and JustFlix remembers your choice.

![The Fix match window](img/fix.webp "Pick the right title")

If nothing fits, use `Enter a local title manually`. Titles JustFlix wasn't sure about are listed under `Review` at the top.

## Watch something
Click `Play`. Move the mouse to show the controls: subtitles and sound at the top, the time bar with play, skip and volume at the bottom. They hide again after a few seconds, along with the pointer.

![The player](img/player.webp "Subtitles, sound and Open in another player at the top; the time bar, play, skip and volume at the bottom")

| Key | Does |
|---|---|
| [[Space]] | Play or pause |
| [[←]] [[→]] | Back or forward 10 seconds |
| [[Shift]] + [[←]] [[→]] | Back or forward 5 seconds |
| [[↑]] [[↓]] | Volume up or down |
| [[M]] | Mute |
| [[F]] | Full screen |
| [[C]] | Next subtitle track |
| [[Esc]] | Shrink to the mini player |

JustFlix remembers where you stopped. In a series, it offers the next episode when one ends.

### Sound and subtitles
- **Sound:** if a file has more than one language, pick it in the sound menu at the top. JustFlix remembers your language and picks it next time.
- **Subtitles:** pick them in the subtitle menu at the top. Subtitles inside the file are listed on their own, and so are subtitle files next to the video when they share its name (`Movie.2024.en.srt`), carry the episode code (`S01E02`), sit in a `Subs` folder, or the video is alone in its folder.
- **More subtitles:** click `CC ＋`. **In this folder** lists every other subtitle file beside the video: click one to use it, and JustFlix remembers it. `Search online subtitles` finds them for this exact title and episode, `Choose a subtitle file…` adds one from anywhere, and `Timing` moves them earlier or later if they're out of sync. JustFlix reads `.srt`, `.vtt`, `.ass` and `.ssa` files.

![The subtitle panel](img/subtitles.webp "Subtitles from inside the file, from your PC, or online, plus timing")

### Mini player
Press [[Esc]] (or click `Mini`) and the video shrinks into a small window while it keeps playing. Browse your library, read about something else, add to your watchlist.

- Drag the mini player anywhere.
- Drag its top-left corner to resize it. It remembers the size.
- Double-click it, or press [[Enter]], to go back to full size.

![The mini player over the library](img/mini.webp "Keep watching while you browse")

### Files that need converting
Some files have picture or sound the built-in player can't play directly, such as Dolby Digital, DTS or some HEVC video. JustFlix converts them as they play. A yellow line in the player bar says what it's doing, for example *audio converted losslessly (FLAC)*. Sound stays lossless.

If the picture stutters while only the sound is converted, JustFlix notices, converts the picture too, and remembers that file. To do this from the first second for every such file, go to **Settings → Smooth playback** and choose `Always`. You can also click the yellow line to switch it by hand.

## My Videos
For anything that isn't a film or series: holiday clips, YouTube downloads, recordings.

1. Go to `Library` and click `+ My videos folder`.
2. Each video gets its own card under **My Videos**, named from its file name, with a picture taken from the video. Nothing is looked up online.
3. To rename one, open it and click `Edit details`. Change the name, year and description.
4. For a poster, click `Choose a picture…`, or `Use a frame from the video`.

![Editing a home video](img/edit.webp "Rename it and give it a poster. The file on your PC keeps its name.")

> **Tip:** Films and series have `Change poster` too, if you'd rather see your own picture. `Back to the official poster` undoes it.

## Delete from your PC
To free up space, open a title and click `Delete from PC…` under **Files on this PC**.

1. Choose **Only the video files** (tick the episodes you want gone) or **The whole folder**.
2. If that folder holds other titles in your library, JustFlix warns you.
3. Tick `I understand` and click `Delete`.

![The delete window](img/delete.webp "Files go to the Recycle Bin")

In the Windows app, files go to the **Recycle Bin**, so you can get them back. The browser version can't use the Recycle Bin and deletes for good. It says so in red first.

## Keep your library up to date
- **New files:** JustFlix checks your folders when it opens and every 30 minutes. Click `Rescan` at the top to check now.
- **Moved or renamed a folder?** In `Library`, remove the old folder and add the new one.
- **Backup:** `Library → Save backup` saves your corrections, watchlist, progress, added subtitles, posters and settings to one file. `Restore…` brings them back here or on another PC.
- **Duplicates:** `Library → Find duplicates` lists titles and episodes you have more than once.

![The Library window](img/library.webp "Folders, rescan, backup and duplicates")

## Make it yours
Open `Settings`:

![Settings](img/settings.webp "Changes apply at once and are remembered")

- **Appearance:** dark, light, or match Windows. The moon and colour buttons next to the search box do the same.
- **Theme colour:** any colour you like. The logo follows it.
- **Background:** flowing colour, a still glow, or plain.
- **Card size**, **Hover previews**, **TV mode** (bigger everything, for a TV across the room) and **Featured banner rotates**.
- **Smooth playback:** see *Files that need converting* above.

## Something went wrong?
**A title has the wrong poster or name.** Use `Fix match`.

**No ratings on some titles.** IMDb and Rotten Tomatoes don't have scores for every title, especially new or regional films. JustFlix shows *Unavailable* rather than making one up.

**A video won't play, or plays without sound.** Try `Other player`. If that plays it, tell us which file it was.

**The picture stutters.** Turn on **Settings → Smooth playback → Always**, or click the yellow line in the player bar.

**A folder shows "can't be found".** The drive is unplugged or the folder moved. Plug it back in and click `Rescan`, or remove the folder and add it again.

**Windows blocks the download or the app.** Click `More info` → `Run anyway`. JustFlix is safe, just not signed with a paid certificate yet.

Still stuck? Email [hello@madebyparadox.com](mailto:hello@madebyparadox.com), or chat with us on WhatsApp: the code is at the bottom of **Settings**, next to the code for this app's page on madebyparadox.com.

## Privacy
Your videos never leave your PC, and JustFlix has no account and no tracking. To fill in details, it looks up titles by name on free public catalogues: Cinemeta for posters and details, Wikidata for Rotten Tomatoes scores and languages, and OpenSubtitles when you ask for subtitles. Trailers open on YouTube. Everything it downloads is saved on your PC, so it works offline afterwards.
