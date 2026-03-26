# 🚀 Smart AI Resume Parser (Django + Gemini AI)

Welcome to the **Smart AI Resume Parser**! This is a modern, AI-powered web application built with Django. It acts as an Applicant Tracking System (ATS) that automatically reads uploaded resumes (PDF or Word docs) and perfectly extracts the candidate's Name, Email, Phone Number, and Technical Skills.

---

## 🧠 The Journey: Why AI instead of hardcoded rules?
When this project started, it used **Regular Expressions (Regex)** and hardcoded rules to find candidate data (e.g., "Look for the word *CONTACT* and grab the next line"). 

**The Problem:** Every human formats their resume differently. If a candidate put their job title at the top instead of their name, or used a creative layout, the rule-based script would break. Writing rules for infinite resume layouts is impossible.

**The Solution:** We pivoted to a **Large Language Model (LLM)**. By extracting the raw text and passing it directly to **Google's Gemini 2.5 Flash API**, the AI acts as a human reader. It understands context, looks past weird formatting, and reliably returns a perfect, structured JSON dictionary every single time.

---

## 🛠️ How It Works (The Core Logic)

1. **The Upload (`upload.html`):** The user uploads a `.pdf` or `.docx` file using a sleek Bootstrap 5 interface.
2. **The Extraction (`utils.py`):** The app uses `pdfplumber` (for PDFs) or `python-docx` (for Word files) to strip out all the messy, raw text hidden inside the document.
3. **The AI Brain (`utils.py`):** We take that raw text, package it into a strict prompt, and send it directly to Google Gemini's servers using Python's `requests` library. 
4. **The Cleanup (`views.py`):** Gemini sends back a structured JSON dictionary. We clean the data and pass it to the frontend.
5. **The Dashboard (`upload.html`):** The candidate's details and skills are dynamically rendered on the screen using interactive badges and professional UI cards.

---

## 📁 Project Structure (Where the magic happens)

If you are a beginner looking at this code, here are the most important files:

* `parser/views.py`: **The Traffic Cop.** This file receives the uploaded resume, hands it to the extraction tools, gets the dictionary back, and sends it to the webpage.
* `parser/utils.py`: **The Engine.** This is where the heavy lifting happens. It contains the logic to open PDFs/Word docs and the function that talks directly to the Gemini API.
* `parser/templates/parser/upload.html`: **The Face.** The frontend HTML, styled heavily with Bootstrap 5, to make the upload form and result cards look like a professional enterprise app.

---

## 💻 The Core Code Explained

Here is a look at the exact prompt we use to control the AI. Notice how we strictly command it to return *only* a JSON dictionary. This ensures our Python app can read the response without crashing:

```python
prompt = f"""
You are a highly accurate Applicant Tracking System (ATS).
Read the following resume text and extract the candidate's details.
Return ONLY a valid JSON dictionary with exactly these four keys:
- "name": The candidate's full name.
- "email": The candidate's email address.
- "phone": The candidate's phone number.
- "skills": A list of technical and professional skills found in the text.

If a field is missing, use "Not Found" (or an empty list for skills).
Do not include any markdown formatting like ```json. Just return the raw dictionary.

Resume Text:
{text}
"""