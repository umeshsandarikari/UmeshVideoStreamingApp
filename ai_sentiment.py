import requests
from config import Config

def analyze_sentiment(text):
    # Uses Azure Text Analytics sentiment endpoint
    endpoint = Config.AZURE_TEXT_ANALYTICS_ENDPOINT.rstrip("/") + "/text/analytics/v3.1/sentiment"
    key = Config.AZURE_TEXT_ANALYTICS_KEY
    if not (endpoint and key):
        return {"sentiment": "unknown", "confidenceScores": {}}
    headers = {"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/json"}
    body = {"documents": [{"id":"1","language":"en","text": text}]}
    resp = requests.post(endpoint, headers=headers, json=body)
    data = resp.json()
    try:
        doc = data["documents"][0]
        return {"sentiment": doc["sentiment"], "confidenceScores": doc["confidenceScores"]}
    except Exception:
        return {"sentiment": "unknown", "confidenceScores": {}}
