import firebase_admin
from firebase_admin import credentials, firestore

# Path to your downloaded service account key (see README setup steps)
SERVICE_ACCOUNT_PATH = "serviceAccountKey.json"

cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
firebase_admin.initialize_app(cred)

db = firestore.client()
