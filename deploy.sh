#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# Replace with your GCP Project ID
PROJECT_ID="YOUR_GCP_PROJECT_ID"
SERVICE_NAME="personal-chat-assistant"
REGION="us-central1" # Or your preferred region

# Check if project ID is set
if [ "$PROJECT_ID" == "YOUR_GCP_PROJECT_ID" ]; then
    echo "Please replace YOUR_GCP_PROJECT_ID with your actual GCP Project ID in deploy.sh"
    exit 1
fi

# Enable required services
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Build the docker image using Google Cloud Build
gcloud builds submit --tag "gcr.io/${PROJECT_ID}/${SERVICE_NAME}" .

# Deploy the image to Google Cloud Run
gcloud run deploy "${SERVICE_NAME}" \
  --image "gcr.io/${PROJECT_ID}/${SERVICE_NAME}" \
  --platform "managed" \
  --region "${REGION}" \
  --allow-unauthenticated

echo "Deployment successful. Your service is available at the URL provided above."
