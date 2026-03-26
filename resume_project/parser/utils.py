import pdfplumber
import docx
import json
import os
import requests
from django.conf import settings

# Put your newly generated API key right here
GEMINI_API_KEY = "YOUR_API_KEY_HERE"

def extract_text_from_file(file_path):
    """Reads PDF or DOCX and returns raw text."""
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    try:
        if ext == '.pdf':
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
        elif ext in ['.doc', '.docx']:
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
    except Exception as e:
        print(f"Error reading file: {e}")
    return text

def parse_resume_data(text):
    """Bypasses the Google library and talks to the Gemini server directly."""
    
    # The direct web address to the newest Gemini 1.5 Flash model
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    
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

    # Format the message exactly how Google's servers expect it
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }
    headers = {'Content-Type': 'application/json'}

    try:
        # Send the message directly over the web
        response = requests.post(url, json=payload, headers=headers)
        response_data = response.json()
        
        # If there is an error from Google, this will catch it and tell us why
        if 'error' in response_data:
            error_msg = response_data['error']['message']
            print(f"Google Server Error: {error_msg}")
            return {"name": f"API Error: {error_msg[:40]}...", "email": "Error", "phone": "Error", "skills": []}

        # Dig into the response to get the AI's text
        ai_text = response_data['candidates'][0]['content']['parts'][0]['text']
        
        # Strip out any markdown formatting
        cleaned_response = ai_text.replace('```json', '').replace('```', '').strip()
        
        return json.loads(cleaned_response)
        
    except Exception as e:
        print(f"Direct Request Error: {str(e)}")
        return {"name": "Request Error - Check Terminal", "email": "Error", "phone": "Error", "skills": []}

def save_dict_to_json(data_dict, output_filename="resume_data.json"):
    """Saves the dictionary to a JSON file."""
    file_path = os.path.join(settings.BASE_DIR, output_filename)
    with open(file_path, 'w') as json_file:
        json.dump(data_dict, json_file, indent=4)
    return file_path