from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from .utils import extract_text_from_file, parse_resume_data, save_dict_to_json
import os

def upload_resume(request):
    context = {}
    # 1. Changed 'resume' to 'resume_file' to match the new HTML input name
    if request.method == 'POST' and request.FILES.get('resume_file'):
        uploaded_file = request.FILES['resume_file']
        
        # Save file temporarily
        fs = FileSystemStorage()
        filename = fs.save(uploaded_file.name, uploaded_file)
        file_path = fs.path(filename)
        
        # Extract Text
        raw_text = extract_text_from_file(file_path)
        
        # Parse into Dictionary
        resume_dictionary = parse_resume_data(raw_text)
        
        # Save to JSON
        json_path = save_dict_to_json(resume_dictionary, f"{filename}_data.json")
        
        # Clean up the temporary uploaded file
        os.remove(file_path)
        
        # 2. Changed 'result' to 'data' to match the new HTML template variables
        context['data'] = resume_dictionary
        context['json_saved_at'] = json_path
        context['raw_text'] = raw_text

    return render(request, 'parser/upload.html', context)