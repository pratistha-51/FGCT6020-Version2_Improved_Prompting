# AI Storytelling Assistant - Version 2 (Improved prompting and user controls)
Structured system prompt, tone/point-of-view/creativity controls, edit-before-accept, undo.

## Quick start (Windows)
1. Install Python 3.11, VS Code and Ollama. Open the Ollama app.
2. In a terminal: `ollama pull llama3.2:3b`  (use `llama3.2:1b` if you have 8 GB RAM, and edit config.py)
3. Open this folder in VS Code, open the Terminal, then run:
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python check_setup.py
   streamlit run app.py

## Run the automatic experiment
   python run_experiment.py 3     (quick test of 3 prompts)
   python run_experiment.py       (all prompts)
Results go to outputs/results_v2.csv - open in Excel and fill in the scoring columns.

## Run the tests
   python -m pytest -q

## Files
app.py (interface) | prompts.py (the prompt logic) | llm_utils.py (talks to Ollama) | logger.py (saves logs)
run_experiment.py (batch tests) | test_prompts.json (story world + test prompts) | config.py (model name)
