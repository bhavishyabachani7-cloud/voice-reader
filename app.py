from flask import Flask, render_template_string, request
import PyPDF2
import edge_tts
import asyncio
import os
import time

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html>
<head>
<title>Smart Voice Reader</title>
<style>
body { background:#121212; color:white; font-family:sans-serif; text-align:center; }
textarea { width:90%; height:220px; background:#1e1e1e; color:white; padding:10px; }
button, select { padding:10px; margin:5px; background:#333; color:white; border:none; cursor:pointer; }
button:hover { background:#555; }
</style>
</head>
<body>

<h2>Smart Voice Reader</h2>

<p style="color:gray;">Convert PDF or text into AI voice</p>

<form method="POST" enctype="multipart/form-data">
<input type="file" name="file">
<button type="submit">Upload PDF</button>
</form>

<form method="POST" action="/generate">
<textarea name="text">{{text}}</textarea><br>

<select name="voice">
<option value="en-IN-NeerjaNeural">Female (India)</option>
<option value="en-IN-PrabhatNeural">Male (India)</option>
</select>

<br>
<button type="submit">Generate Audio</button>
</form>

{% if audio %}
<h3>Audio Player</h3>
<audio controls>
<source src="{{audio}}" type="audio/mp3">
</audio>

<br><br>

<a href="{{audio}}" download>
<button>Download MP3</button>
</a>
{% endif %}

<br><br>

<p style="color:gray; font-size:12px;">
This tool is for educational use only. Do not upload sensitive data.
</p>

</body>
</html>
'''

def extract_pdf(file):
    text = ""
    reader = PyPDF2.PdfReader(file)
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

@app.route('/', methods=['GET', 'POST'])
def index():
    text = ""

    if request.method == 'POST':
        file = request.files.get('file')
        if file and file.filename.endswith('.pdf'):
            text = extract_pdf(file)

    return render_template_string(HTML, text=text)

@app.route('/generate', methods=['POST'])
def generate():
    text = request.form['text']
    voice = request.form['voice']

    if not text.strip():
        return render_template_string(HTML, text="No text provided")

    if not os.path.exists('static'):
        os.mkdir('static')

    filename = f"static/output_{int(time.time())}.mp3"

    async def create_audio():
        tts = edge_tts.Communicate(text, voice)
        await tts.save(filename)

    asyncio.run(create_audio())

    return render_template_string(HTML, text=text, audio=filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)