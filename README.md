# Personal Chat Assistant

This is a full-stack personal chat assistant with a React frontend and a FastAPI backend.

## Features

- **Chat Interface:** A traditional chat layout with session management.
- **Integrations:** Supports integrations with external services like Gmail.
- **LLM:** Uses Groq for fast and powerful language model responses.
- **Deployment:** Can be easily deployed to Google Cloud Run.

## Project Structure

- `frontend/`: The React frontend.
- `backend/`: The FastAPI backend.
- `Dockerfile`: For building the production image.
- `deploy.sh`: For deploying to Google Cloud Run.

## Running Locally

### Backend

1.  **Navigate to the backend directory:**
    ```bash
    cd backend
    ```

2.  **Create a virtual environment and activate it:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Create a `.env` file from the example:**
    ```bash
    cp .env.example .env
    ```
    You will need to add your `GROQ_API_KEY` to this file.

5.  **Run the backend server:**
    ```bash
    uvicorn main:app --reload
    ```
    The backend will be running at `http://localhost:8000`.

### Frontend

1.  **Navigate to the frontend directory:**
    ```bash
    cd frontend
    ```

2.  **Install the dependencies:**
    ```bash
    npm install
    ```

3.  **Run the frontend development server:**
    ```bash
    npm run dev
    ```
    The frontend will be running at `http://localhost:5173`.

## Deployment

To deploy the application to Google Cloud Run, follow these steps:

1.  **Make sure you have the `gcloud` CLI installed and authenticated.**

2.  **Edit the `deploy.sh` script and replace `YOUR_GCP_PROJECT_ID` with your actual GCP Project ID.**

3.  **Make the script executable:**
    ```bash
    chmod +x deploy.sh
    ```

4.  **Run the deployment script:**
    ```bash
    ./deploy.sh
    ```
    The script will build the Docker image, push it to Google Container Registry, and deploy it to Cloud Run.
