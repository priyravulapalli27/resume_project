# Resume Matcher

## First run on Windows
1. Extract the ZIP to D:\ResumeMatcher. In VS Code use File > Open Folder and select the folder containing app.py.
2. Open Terminal > New Terminal (PowerShell). Use Python 3.11 or 3.12. Run these lines one at a time.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If Python is missing, install Python with PATH enabled or try py instead of python in the first line. Using the virtual environment's Python directly avoids PowerShell activation issues. Press Ctrl+C to stop. Next time run just the last command.

## Try it
Tick the sample box. Expect 4 of 6 terms (67%). The sample mentions Python but gives no project example. DAX and data cleaning are absent. Untick the box to upload your files or paste both texts. Review the extracted text and edit the comma-separated requirements. Results update automatically after you click outside the box. Download feedback to keep a text copy.

## Optional chat
Stop the app. In PowerShell run the following once if you have no .env yet.

```powershell
Copy-Item .env.example .env
```

Open .env in VS Code and enter your own key after GROQ_API_KEY= from https://console.groq.com/keys. Change GROQ_MODEL if the example model is unavailable on your account. Save and restart. Never share .env or commit it to Git. Check Groq usage limits and costs. Remove private details before enabling chat. Each question sends both texts, the report and up to six recent messages to Groq. Verify all AI suggestions.

Try asking “Which required skills are missing versus preferred skills?” or “Rewrite my summary in two lines using only facts from the resume.”

## How the code works
- app.py builds the Streamlit interface, handles inputs and sends optional chat questions.
- matcher.py reads files, detects terms from a small dictionary, separates sections by heading and suggests edits. Extend terms and aliases here for other roles.
- test_matcher.py checks detection, sample results and screen updates. Run .\\.venv\\Scripts\\python.exe -m unittest from the project folder.

Coverage = distinct selected terms found / distinct selected terms. Each term counts once. Review manually for synonyms, negative statements, years of experience, degrees and mandatory qualifications. The score cannot predict an employer's decision. Scanned PDFs need OCR first. Columns and tables may change extraction order. Paste corrected text if necessary. Use clear English headings such as Summary, Skills, Experience, Projects and Education on separate lines.
