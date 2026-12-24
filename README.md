# AutoDiary for Windows 10 and 11

A local English diary. Each typed or spoken moment becomes a short first-person paragraph on a dated page.

## First run

1. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/) with the Python launcher and Tcl/Tk. Install and open [Ollama for Windows](https://ollama.com/download/windows).
2. Double-click **Setup.cmd** once while online. It pulls Qwen2.5 1.5B (about 1 GB for the model, plus Ollama and Python).
3. For dictation, allow microphone access and enable Online speech recognition in Windows speech privacy settings. Windows Voice Typing (Win+H) requires internet and can send audio to Microsoft. Use typed notes for offline privacy.
4. Leave Ollama running and double-click **AutoDiary.cmd**. Diary drafting uses local Ollama. No API key required.

## Record and review

1. Choose your preferred supported input language with **Win+Space** (for example English India or English US). Click **Voice typing (Win+H)** and wait for Windows to show Listening. Use the Windows microphone control to start or stop. If necessary, click inside Notes & transcript and press **Win+H** directly. Wait for the final words, correct any mistakes, then click **Draft with AI** or press Ctrl+Enter. If words still look wrong, check the default input microphone in Windows Sound settings and compare Win+H in Notepad.
2. Try "Yesterday at six PM I went running. Today at seven thirty AM I ate breakfast." The app sends the sentences and local reference time to Ollama with a JSON schema. Use an up-to-date Ollama version with structured output support. An example reply is

   ```json
   {"entries":[
     {"date":"2025-12-31","time":"18:00","content":"I went running."},
     {"date":"2026-01-01","time":"07:30","content":"I ate breakfast."}
   ]}
   ```

3. Review each suggestion. Edit the date (YYYY-MM-DD), time (24-hour HH:MM) and paragraph. **Add to diary** saves only that entry and opens its day. **Skip** discards the suggestion. After the last decision the transcript clears.

Windows Voice Typing may leave out the colon. “At 1030” means 10:30. For 22:30 say “at 1030 PM” or enter “at 2230”.\n
New suggestions show the event time in the time field. For example, “By 7:30 I came back” becomes “I came back.” under 07:30. Durations and ranges stay in the text. Existing pages and manual edits are unchanged.\n
AutoDiary asks the model to proofread without embellishing. When the number of numeric clock times matches the number of suggestions, the transcript sets their times in order. For example, "this morning at 3:35" sets 03:35. Include AM or PM for clarity. Check the suggested times manually for ranges, spelled-out times or multiple events.\n
Missing dates and times default in the prompt to the Voice typing button time or submission time for direct keyboard input. Speech recognition and the model can misinterpret or omit details. Check each draft. Use short sessions to fit the model context. Failed drafts leave the transcript available for corrections and retry. Closing discards unsaved suggestions.

## Your files

**Open folder** shows %USERPROFILE%\AutoDiary. Open YYYY-MM-DD.txt in Notepad. The matching JSON stores accepted text and times. New entries do not store audio or raw transcripts. Earlier versions may have saved original notes. Both files are unencrypted. Back up both and use one app instance at a time. Manual changes to a text page are backed up as an edited copy when the app next rebuilds that day from JSON.

Run tests with `py -3 -m unittest -v`. Tests simulate the Windows shortcut and model responses.

For a short note like “Yesterday I slept around 1030”, the review shows “Slept.” under 10:30 on the previous day. Use 1030 PM for 22:30.
