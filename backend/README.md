# Backend

This is the FastAPI backend for the Personal Chat Assistant.

## Development

To run the backend locally, follow these steps:

1.  **Create a virtual environment and activate it:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

2.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Create a `.env` file from the example:**
    ```bash
    cp .env.example .env
    ```
    You will need to add your `GROQ_API_KEY` to this file.

4.  **Run the backend server:**
    ```bash
    uvicorn main:app --reload
    ```
    The backend will be running at `http://localhost:8000`.
