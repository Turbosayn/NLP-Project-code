# ⚽ SoccerCommentator AI ⚽

This project is an AI system that generates real-time soccer commentary by combining visual understanding of match clips with knowledge-based reasoning.

## Features

- Multimodal Analysis: Analyzes video clips to detect key events (e.g., shooting goal).
- Knowledge-Augmented: Queries the Wikidata knowledge graph to retrieve accurate, up-to-date information about players, including their nationality, current team, and position.
- Generative Commentary: Uses a local Large Language Model (Ollama with Llama 3) to produce creative, context-aware commentary.
- Text-to-Speech: Converts the generated commentary into audio for a realistic broadcast feel.
- Interactive UI: A simple and intuitive web interface built with Streamlit allows users to upload clips and select players.

## System Architecture

The system is a functional multi-agent pipeline:

1.  Vision Agent (`vision_module.py`): Uses a pre-trained VideoMAE model from Hugging Face to analyze the video and identify the primary action.
2.  Knowledge Agent (`knowledge_module.py`): Takes a player name, sends a SPARQL query to Wikidata to retrieve factual data, and returns a structured dictionary.
3.  Generation Agent (`commentary_module.py`): Synthesizes the outputs from the Vision and Knowledge agents into a single prompt and uses a local LLM to generate creative commentary.
4.  Orchestrator & UI (`app.py`): A Streamlit application that manages the user interface, orchestrates the agent pipeline, and handles text-to-speech conversion.

## How to Run

### Prerequisites

- Python 3.9+
- [Ollama](https://ollama.com/) installed and running.
- The `llama3` model pulled via `ollama pull llama3`.

### Setup

1.  Clone the repository (or set up the project folder).
2.  Install dependencies:
    - pip install -r requirements.txt
3.  Run the application:
    - streamlit run app.py
4.  Your browser will open with the application running.