# Lorey: The Story Assistant

<p align="center">
  <img src="static/lorey.png" alt="Lorey Logo" width="200">
</p>

Lorey is a web-based story writing assistant that combines a distraction-free writing environment with AI-powered text editing and local image generation. Everything runs locally — no cloud API keys required.

## Features

### Writing Area
- Full-page text editor optimized for long-form writing
- Live word count
- Save your work as `.txt` or `.docx` files
- Load existing `.txt`, `.doc`, or `.docx` files back into the editor

### AI Editor
Three editing modes powered by a local LLM via [Ollama](https://ollama.com/):

- **Light Edit** — Fixes grammar, spelling, and punctuation while preserving your voice
- **Heavy Edit** — Rewrites passages to improve prose quality, flow, pacing, and imagery
- **Extend** — Continues the story from where it left off, matching your tone and style

Highlight text in the writing area, pick a mode, and click Apply. A diff view shows the original vs. edited text, and you can accept or reject the changes.

### Image Generator
- Highlight a descriptive passage in the writing area
- Click Generate Image to create an illustration using [Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo)
- The highlighted text is sent directly as the image prompt
- Generated images appear in a gallery with download and delete options
- All images are saved to the `generated_images/` directory

## Architecture

```
lorey/
├── app.py                  # FastAPI server and API routes
├── static/
│   ├── index.html          # Single-page app
│   ├── style.css           # Dark blue/black theme
│   ├── script.js           # Frontend logic
│   └── lorey.png           # Logo
├── services/
│   ├── __init__.py
│   ├── editor.py           # Ollama/LLM integration for text editing
│   └── image_gen.py        # Z-Image-Turbo pipeline for image generation
├── generated_images/       # Output directory for generated images
├── requirements.txt
└── README.md
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Serve the web app |
| `POST` | `/api/edit` | Edit text via LLM (`{text, mode}` -> edited text) |
| `POST` | `/api/generate-image` | Generate an image from a text prompt |
| `POST` | `/api/save` | Download story as `.txt` or `.docx` |
| `POST` | `/api/upload` | Upload a `.txt`, `.doc`, or `.docx` file |
| `GET` | `/api/images` | List all generated images |
| `DELETE` | `/api/images/{filename}` | Delete a generated image |

## Prerequisites

- **Python 3.10+**
- **CUDA-capable GPU** — Required for Z-Image-Turbo image generation
- **[Ollama](https://ollama.com/)** — Local LLM server for text editing

## Setup

### 1. Install Ollama and pull the model

```bash
# Install Ollama (see https://ollama.com/download)
curl -fsSL https://ollama.com/install.sh | sh

# Pull the Nemotron model
ollama pull nemotron-3-nano
```

### 2. Install Python dependencies

```bash
cd /home/fantasy_assistant
pip install -r requirements.txt
```

### 3. Start the application

Make sure Ollama is running (it starts automatically after install, or run `ollama serve`), then:

```bash
python app.py
```

The app will be available at **http://localhost:8000**.

## Usage

1. **Write** — Type or paste your story into the writing area on the left
2. **Edit** — Highlight a passage, switch to the AI Editor tab, choose a mode (Light Edit, Heavy Edit, or Extend), and click Apply. Review the diff and accept or reject
3. **Generate Images** — Highlight a descriptive passage, switch to the Image Generator tab, and click Generate Image. The image appears inline and is added to the gallery
4. **Save/Load** — Use the format dropdown and Save button to download your story as `.txt` or `.docx`. Click Load to upload an existing file

## Tech Stack

- **[FastAPI](https://fastapi.tiangolo.com/)** + **[Uvicorn](https://www.uvicorn.org/)** — Web server
- **[Ollama](https://ollama.com/)** + **[NVIDIA Nemotron-3-Nano-30B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16)** — Local LLM for text editing (accessed via OpenAI-compatible API)
- **[Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo)** — Local image generation via HuggingFace Diffusers
- **[python-docx](https://python-docx.readthedocs.io/)** — Word document read/write support
- **Vanilla HTML/CSS/JS** — Frontend with no framework dependencies

## Configuration

The LLM model and Ollama endpoint can be changed in `services/editor.py`:

```python
MODEL = "nemotron-3-nano"
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
```

To use a different Ollama model, change the `MODEL` variable to match the name shown by `ollama list`.

Image generation parameters can be adjusted in `services/image_gen.py`:

```python
pipe(
    prompt,
    num_inference_steps=9,    # Increase for higher quality (slower)
    guidance_scale=0.0,       # Increase for stronger prompt adherence
)
```

## License

This project is provided as-is for personal and educational use.
