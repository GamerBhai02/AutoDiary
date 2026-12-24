# AutoDiary for Windows 10 and 11

A local English diary. Each typed or spoken moment becomes a short first-person paragraph on a dated page.

## First run

1. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/) with the Python launcher and Tcl/Tk. Install and open [Ollama for Windows](https://ollama.com/download/windows).
2. Double-click **Setup.cmd** once while online. It pulls Qwen2.5 1.5B (about 1 GB for the model, plus Ollama and Python).
3. For dictation, install English speech recognition under Windows language options and allow desktop apps to use your microphone. This requires an English recognizer compatible with System.Speech.
4. Leave Ollama running and double-click **AutoDiary.cmd**. After setup, writing uses the local Ollama server and speech uses the Windows desktop recognizer. No API key required.

## Record and review

1. Click **Record**, wait for **Listening**, then speak. Pause between thoughts. Windows transcribes multiple phrases and shows them in the notes box. Click **Stop recording** to finish and automatically draft from the transcript and any typed notes. For typing alone, click **Draft with AI** or press Ctrl+Enter.
2. Try "Yesterday at six PM I went running. Today at seven thirty AM I ate breakfast." The app sends the sentences and local reference time to Ollama with a JSON schema. Use an up-to-date Ollama version with structured output support. An example reply is

   ```json
   {"entries":[
     {"date":"2025-12-31","time":"18:00","content":"I went running."},
     {"date":"2026-01-01","time":"07:30","content":"I ate breakfast."}
   ]}
   ```

3. Review each suggestion. Edit the date (YYYY-MM-DD), time (24-hour HH:MM) and paragraph. **Add to diary** saves only that entry and opens its day. **Skip** discards the suggestion. After the last decision the transcript clears.

Missing dates and times default in the prompt to recording start or typed submission time. Speech recognition and the model can misinterpret or omit details. Check each draft. Use short sessions to fit the model context. Failed drafts leave the transcript available for corrections and retry. Closing discards unsaved suggestions.

## Your files

**Open folder** shows %USERPROFILE%\AutoDiary. Open YYYY-MM-DD.txt in Notepad. The matching JSON stores accepted text and times. New entries do not store audio or raw transcripts. Earlier versions may have saved original notes. Both files are unencrypted. Back up both and use one app instance at a time. Manual changes to a text page are backed up as an edited copy when the app next rebuilds that day from JSON.

Run tests with `py -3 -m unittest -v`. Tests simulate speech and model responses.
