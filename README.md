# RAG Chatbot v1 - Assistant ERP Transport & Logistique

Un chatbot RAG (Retrieval-Augmented Generation) local pour assister les utilisateurs avec un guide d'utilisation ERP.

## Structure du projet

```
rag_chatbot_v1/
│
├─ main.py              # Application principale
├─ rag/                 # Module RAG
│   ├─ loader.py        # Chargement PDF
│   ├─ chunker.py       # Découpage du texte
│   ├─ embeddings.py    # Vectorisation TF-IDF
│   ├─ retriever.py     # Recherche sémantique
│   └─ formatter.py     # Formatage et génération hybride
├─ requirements.txt     # Dépendances Python
└─ README.md           # Documentation
```

## Installation

1. Installer Python 3.8+
2. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```

3. Installer Ollama (optionnel) :
   ```bash
   # Windows
   curl -fsSL https://ollama.ai/install.sh | sh
   # Ou télécharger depuis ollama.ai
   ```

4. Télécharger le modèle Mistral :
   ```bash
   ollama pull mistral
   ```

## Utilisation

1. Placer votre fichier `guide_erp.pdf` dans le répertoire racine
2. Lancer l'application :
   ```bash
   python main.py
   ```

## Fonctionnalités

- **RAG local** : Pas de dépendance cloud
- **Hybride** : IA locale (Ollama) + règles déterministes
- **TF-IDF** : Embeddings locaux avec scikit-learn
- **Fallback** : Fonctionne même sans IA

## Dépendances

- `scikit-learn` : Vectorisation TF-IDF et similarité cosinus
- `PyPDF2` : Extraction de texte depuis PDF
- `ollama` (optionnel) : Génération locale avec Mistral
