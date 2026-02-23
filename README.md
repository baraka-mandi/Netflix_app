# Netflix NLP-GraphQL App

A Full-Stack application that allows you to CRUD (Create, Read, Update, Delete) a Netflix dataset using natural language. It uses **Ollama (llama3.2)** to translate English into GraphQL queries, which are executed by a **Flask** backend.

## Prerequisites

1.  **Python 3.8+** installed.
2.  **Ollama** installed and running.
    * Download from [ollama.com](https://ollama.com).
    * Run: `ollama pull llama3.2` in your terminal.

## Installation Steps

1.  **Create Project Folder**:
    Create a folder named `netflix_app` and place all the provided files inside.

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Prepare Data**:
    Ensure `Netflix.csv` is in the root folder. Run the conversion script:
    ```bash
    python convert_data.py
    ```
    This creates `netflix.json`.

4.  **Run the Backend**:
    Open a terminal and run:
    ```bash
    python app.py
    ```
    *Keep this terminal open.*

5.  **Run the Frontend**:
    Open a **new** terminal and run:
    ```bash
    streamlit run app_gui.py
    ```

## Usage

1.  Open the Streamlit URL (usually http://localhost:8501).
2.  Type a command like:
    * "Find the movie Taxi Driver"
    * "Add a movie called 'My AI Movie' released in 2024 of type MOVIE"
    * "Update 'My AI Movie' description to 'A story about code'"
    * "Delete the movie 'My AI Movie'"
3.  The AI will generate the query, and the backend will execute it.

