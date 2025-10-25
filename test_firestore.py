import os
from google.cloud import firestore
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def main():
    print("Conectando a Firestore...")
    project_id = os.getenv("GCLOUD_PROJECT") or os.getenv("GOOGLE_CLOUD_PROJECT")
    print(f"Usando proyecto: {project_id}")
    db = firestore.Client(project=project_id)

    doc_ref = db.collection("traliogo_test").document("demo")
    doc_ref.set({
        "nombre": "TralioGo",
        "estado": "Conectado con éxito desde Python -A00394821",
    })

    print("Documento creado")
    doc = doc_ref.get()
    print("Contenido recuperado:", doc.to_dict())

if __name__ == "__main__":
    main()
