#!/bin/bash
set -e

# Deploy personal-chat-assistant to Cloud Run.
# ADK Cloud Run docs: https://google.github.io/adk-docs/deploy/cloud-run/
# API key (AI Studio): create secret GEMINI_API_KEY, set GOOGLE_GENAI_USE_VERTEXAI=false.
# Vertex AI: set GOOGLE_GENAI_USE_VERTEXAI=true + GOOGLE_CLOUD_PROJECT + GOOGLE_CLOUD_LOCATION.

PROJECT_ID="${PROJECT_ID:-$(gcloud config get-value project 2>/dev/null)}"
SERVICE_NAME="${SERVICE_NAME:-personal-chat-assistant}"
REGION="${REGION:-us-central1}"
USE_API_KEY="${USE_API_KEY:-true}"

if [[ -z "$PROJECT_ID" ]]; then
  echo "Error: PROJECT_ID not set. Set it or run: gcloud config set project YOUR_PROJECT_ID"
  exit 1
fi

echo "Deploying $SERVICE_NAME (project=$PROJECT_ID, region=$REGION)"
if [[ "$USE_API_KEY" == "true" ]]; then
  echo "Using API key (GEMINI_API_KEY from Secret Manager). Set USE_API_KEY=false for Vertex AI."
fi
echo ""

gcloud services enable run.googleapis.com cloudbuild.googleapis.com --project="$PROJECT_ID" 2>/dev/null || true

if [[ "$USE_API_KEY" == "true" ]]; then
  # API key mode: GOOGLE_GENAI_USE_VERTEXAI=false + GEMINI_API_KEY from Secret Manager
  gcloud run deploy "$SERVICE_NAME" \
    --source . \
    --region "$REGION" \
    --project "$PROJECT_ID" \
    --allow-unauthenticated \
    --port 8080 \
    --set-env-vars="GOOGLE_GENAI_USE_VERTEXAI=false,GOOGLE_CLOUD_PROJECT=${PROJECT_ID},GOOGLE_CLOUD_LOCATION=${REGION}" \
    --set-secrets="GOOGLE_API_KEY=GEMINI_API_KEY:latest"
else
  # Vertex AI mode (ADC, no API key)
  gcloud run deploy "$SERVICE_NAME" \
    --source . \
    --region "$REGION" \
    --project "$PROJECT_ID" \
    --allow-unauthenticated \
    --port 8080 \
    --set-env-vars="GOOGLE_GENAI_USE_VERTEXAI=true,GOOGLE_CLOUD_PROJECT=${PROJECT_ID},GOOGLE_CLOUD_LOCATION=${REGION}"
fi

echo ""
echo "Deployment complete. Service URL:"
gcloud run services describe "$SERVICE_NAME" --region "$REGION" --project "$PROJECT_ID" --format='value(status.url)'
