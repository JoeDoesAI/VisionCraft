# VisonCraft

A simple Streamlit app that generates images from text prompts using Google's
Gemini `gemini-2.5-flash-image` model ("Nano Banana").

## Setup

```bash
uv sync
```

## API Key

Get a free key from https://aistudio.google.com/apikey, then set it up one of these ways:

**Option A — secrets.toml**
```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# edit the file and paste your key in
```

**Option C** — just paste it into the sidebar field when the app is running.

> Never commit `.streamlit/secrets.toml` with a real key in it.

## Run

```bash
streamlit run app.py
```

## Features

- Text-to-image generation via Gemini
- Adjustable aspect ratio (1:1, 16:9, 9:16, 4:3, 3:4)
- Generate 1–4 images at once
- Download individual images as PNG
- In-session generation history