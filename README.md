# 🎬 Veer - AI Video Assistant

**Transcribe · Summarise · Chat with your meetings**

Veer turns a YouTube video or a local recording into a transcript, a clean summary, key decisions, action items and open questions, and lets you chat with the content using a RAG-powered assistant. Download the results as a PDF in one click.

![Veer - AI Video Assistant](screenshot.png)

---

## ✨ Features

- **Two input options**: paste a **YouTube URL**, or upload a **local video/audio file** (`mp4`, `mkv`, `mov`, `avi`, `webm`, `mp3`, `wav`, `m4a`).
- **Two languages**:
  - **English**, transcribed locally with OpenAI Whisper.
  - **Hinglish**, transcribed and translated to English with Sarvam AI.
- **Automatic analysis**: session title, summary, key decisions, action items and open questions.
- **Chat with your meeting**: ask questions about the transcript and get answers through a RAG (retrieval-augmented generation) pipeline.
- **PDF export**: download the summary, key decisions and action items as a PDF.
- **Live pipeline status**: the sidebar shows each step (audio processing, transcription, title, summary, extraction, RAG) as it runs, and resets for every new analysis.
- **Dark, modern UI** built with Streamlit and custom CSS.

---

## 🧠 How It Works

1. **Audio processing**: downloads the audio (YouTube) or reads the uploaded file, converts it and splits it into chunks.
2. **Transcription**: Whisper (English) or Sarvam AI (Hinglish) transcribes each chunk.
3. **Title and summary**: generated from the full transcript.
4. **Extraction**: pulls out action items, key decisions and open questions.
5. **RAG engine**: the transcript is stored in a vector database so you can ask questions about it.

---

## 🛠️ Tech Stack

| Area | Tools |
|---|---|
| App / UI | Streamlit, custom CSS |
| Transcription | OpenAI Whisper (English), Sarvam AI (Hinglish) |
| Audio | pydub, ffmpeg |
| LLM features | Groq API |
| Vector store | ChromaDB |
| PDF export | ReportLab |
| Language | Python 3 |

---

## 📁 Project Structure

```
.
├── app.py                 # Streamlit web app
├── main.py                # Command-line version of the pipeline
├── requirements.txt       # Python dependencies
├── core/
│   ├── transcriber.py     # Whisper / Sarvam transcription
│   ├── summarizer.py      # Title and summary generation
│   ├── extracter.py       # Action items, decisions, open questions
│   ├── rag_engine.py      # Question answering over the transcript
│   └── vector_store.py    # Vector database handling
└── utils/
    └── audio_processor.py # Download, convert and chunk audio
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/ganeshhshah-jpg/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Install ffmpeg

ffmpeg is required for audio processing.

```bash
brew install ffmpeg              # macOS
# sudo apt install ffmpeg        # Ubuntu / Debian
```

### 4. Add your API keys

Create a file named `.env` in the project root:

```env
GROQ_API_KEY=your_groq_api_key
SARVAM_API_KEY=your_sarvam_api_key
WHISPER_MODEL=small
```

| Variable | Required | Purpose |
|---|---|---|
| `GROQ_API_KEY` | Yes | Powers the language-model steps |
| `SARVAM_API_KEY` | For Hinglish | Hinglish transcription and translation |
| `WHISPER_MODEL` | Optional | Whisper model size (`tiny`, `base`, `small`, ...). Defaults to `small` |

> ⚠️ Never commit your `.env` file. Keep it out of Git.

### 5. Run the app

```bash
streamlit run app.py
```

Open the link shown in the terminal (usually http://localhost:8501).

To run the command-line version instead:

```bash
python main.py
```

---

## 📖 Usage

1. Choose the **language** (English or Hinglish) in the sidebar.
2. Pick a tab: **YouTube URL** or **Local Video**.
3. Paste a link or upload a file, then click **Analyse**.
4. Watch the pipeline status update in the sidebar.
5. Read the summary, key decisions, action items and open questions.
6. Click **Download Summary (PDF)** to save the report.
7. Use **Chat with your Meeting** to ask follow-up questions.

---

## 📝 Notes

- The first English run downloads the Whisper model, which can take a while. Larger models are slower and need more memory.
- Streamlit's default upload limit is 200 MB. To raise it, add `[server]` and `maxUploadSize = 1024` to `.streamlit/config.toml`.
- If you deploy to a cloud host, YouTube may block downloads from server IP addresses. Local file upload is not affected.

---

## 📬 Contact

**Created by Ganesh Shah**

- 📱 Mobile: +91-6206430682
- ✉️ Email: [ganeshhshah@gmail.com](mailto:ganeshhshah@gmail.com)
- 💼 LinkedIn: [linkedin.com/in/ganesh-shah-195774296](https://www.linkedin.com/in/ganesh-shah-195774296)
- 🐙 GitHub: [github.com/ganeshhshah-jpg](https://github.com/ganeshhshah-jpg)
