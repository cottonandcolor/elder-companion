#!/bin/bash
# deploy.sh - Deploy Elder Companion to Google Cloud Run

set -euo pipefail

PROJECT_ID="${GOOGLE_CLOUD_PROJECT:?Set GOOGLE_CLOUD_PROJECT environment variable}"
REGION="${GOOGLE_CLOUD_LOCATION:-us-central1}"
SERVICE_NAME="elder-companion"

echo "=== Elder Companion - Cloud Run Deployment ==="
echo "Project:  $PROJECT_ID"
echo "Region:   $REGION"
echo "Service:  $SERVICE_NAME"
echo ""

gcloud config set project "$PROJECT_ID"

if ! gcloud secrets describe GOOGLE_API_KEY --project="$PROJECT_ID" &>/dev/null; then
    echo "Creating GOOGLE_API_KEY secret..."
    echo "Enter your Google API key:"
    read -s API_KEY
    echo "$API_KEY" | gcloud secrets create GOOGLE_API_KEY \
        --data-file=- \
        --project="$PROJECT_ID"
    echo "Secret created."
fi

echo ""
echo "Deploying to Cloud Run..."
gcloud run deploy "$SERVICE_NAME" \
    --source . \
    --region "$REGION" \
    --project "$PROJECT_ID" \
    --allow-unauthenticated \
    --set-env-vars="GOOGLE_CLOUD_PROJECT=$PROJECT_ID" \
    --set-secrets="GOOGLE_API_KEY=GOOGLE_API_KEY:latest" \
    --timeout=3600 \
    --session-affinity \
    --min-instances=1 \
    --max-instances=5 \
    --memory=1Gi \
    --cpu=2

SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" \
    --region "$REGION" \
    --project "$PROJECT_ID" \
    --format="value(status.url)")

echo ""
echo "=== Deployment Complete ==="
echo "Service URL: $SERVICE_URL"
echo "Open $SERVICE_URL to talk to Sunny!"
