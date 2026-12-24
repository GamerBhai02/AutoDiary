# AutoDiary for Windows 10 and 11

A local English diary. Each typed or spoken moment becomes a short first-person paragraph on a dated page.

## First run

1. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/) with the Python launcher and Tcl/Tk. Install and open [Ollama for Windows](https://ollama.com/download/windows).
2. Double-click **Setup.cmd** once while online. It pulls Qwen2.5 1.5B (about 1 GB for the model, plus Ollama and Python).
3. For dictation, install English speech recognition under Windows language options and allow desktop apps to use your microphone. This requires an English recognizer compatible with System.Speech.
4. Leave Ollama running and double-click **AutoDiary.cmd**. After setup, writing uses the local Ollama server and speech uses the Windows desktop recognizer. No API key required.

## Capture a moment

Click **Dictate**, say one phrase and pause. Recognition ends automatically and the transcript goes straight to the writer. Alternatively type a note and press Ctrl+Enter or **Add to diary**. Only submitted text and explicitly started recordings are processed. Audio is not saved.

Try “Yesterday at eight PM I met Sam for coffee” or “2026-04-03 09:15 Finished my sketch”. The first recognized time sets the position on the page. Use 24-hour HH:MM, AM/PM, noon or midnight. Use yesterday or YYYY-MM-DD for another date. Missing fields default to the current local date and time, even when browsing older pages. Submit separate events individually. Other expressions like “last Friday” are not parsed.

## Your files

**Open folder** shows %USERPROFILE%\AutoDiary. Open YYYY-MM-DD.txt in Notepad. The matching JSON holds original transcripts, typed notes and generated paragraphs. Both files are unencrypted. Back up both and use one app instance at a time. Manual changes to a text page are backed up as an edited copy when the app next rebuilds that day from JSON.

Review generated text and times for errors. If Ollama fails, the original stays on the page. Restart Ollama or run Setup.cmd for future entries. Failed drafts are not retried automatically.

Run tests with `py -3 -m unittest -v`. Tests use simulated writers and require no microphone or model.
