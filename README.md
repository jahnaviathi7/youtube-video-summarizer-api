# 🎥 TubeScribe – YouTube Video Summarizer

**Turn long YouTube videos into short, meaningful summaries using AI.**

TubeScribe is an AI-powered YouTube Video Summarization application that extracts video transcripts, translates supported languages into English, and generates concise summaries, detailed summaries, and key points.

## 🚀 Features

- 🎬 YouTube video URL support
- 📝 Automatic transcript extraction
- ✍️ Manual transcript input
- 🌐 Multilingual transcript support
- 🔄 Translation into English
- 🤖 AI-powered text summarization
- 📌 Short and detailed summaries
- 🔑 Automatic key-point extraction
- 📥 Download transcript
- 📄 Download summary
- 💻 Interactive web interface
- ⚡ FastAPI backend

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| AI / NLP | Hugging Face Transformers |
| Translation Model | facebook/nllb-200-distilled-600M |
| Summarization Model | sshleifer/distilbart-cnn-12-6 |
| Transcript Extraction | youtube-transcript-api |
| API Testing | Swagger UI |

## 🌍 Supported Languages

- English
- Telugu
- Hindi
- Kannada

## 📂 Project Structure

```text
youtube-video-summarizer-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── transcript.py
│   └── summarizer.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/jahnaviathi7/youtube-video-summarizer-api.git
```

### 2. Navigate to the Project Folder

```bash
cd youtube-video-summarizer-api
```

### 3. Create a Virtual Environment

```bash
py -m venv venv
```

### 4. Activate the Virtual Environment

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Backend

```bash
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

Swagger API Documentation:

`http://127.0.0.1:8000/docs`

### 7. Run the Frontend

Open another terminal and run:

```bash
py -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

Open in your browser:

`http://127.0.0.1:5500/index.html`

## 🔄 How It Works

1. User enters a YouTube video URL.
2. The application extracts the video transcript.
3. Users can alternatively provide a manual transcript.
4. Non-English transcripts are translated into English.
5. The AI summarization model processes the transcript.
6. The application generates:
   - Short summary
   - Detailed summary
   - Important key points
7. Users can copy or download the results.

## 🧪 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API home |
| GET | `/about` | Project information |
| POST | `/transcript` | Extract transcript |
| POST | `/summarize` | Generate summary |
| POST | `/download-transcript` | Download transcript |

## 🎯 Project Objective

The main objective of TubeScribe is to reduce the time required to understand lengthy YouTube videos by automatically extracting important information and presenting it in an easy-to-understand format.

## 🔮 Future Enhancements

- Deploy the application online.
- Support additional languages.
- Generate downloadable PDF summaries.
- Add user authentication and summary history.
- Improve summarization accuracy.
- Support longer video transcripts.

## 👩‍💻 Developer

**Athi Jahnavi**

- GitHub: https://github.com/jahnaviathi7/

---

⭐ If you find this project useful, consider giving it a star!
