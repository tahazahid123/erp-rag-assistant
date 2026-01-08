from rag.loader import load_pdf
from rag.chunker import chunk_text, trim_context
from rag.embeddings import embed_texts
from rag.retriever import retrieve
from rag.formatter import erp_prompt, ollama_generate, fallback_rules, generate_erp_response, format_erp_response, validate_response, cleanup_response, classify_intent
from rag.utils import check_faq, check_faq_debug, add_faq_entry, assistant
from rag.indexer import RAGIndexer, create_rag_embeddings
from rag.response_generator import generate_rag_response, format_response_with_context
import os

def filter_procedural_chunks(chunks):
    keywords = [
        "pour créer un règlement",
        "saisie règlement",
        "facture validée",
        "cliquez",
        "renseigner",
        "champs",
        "date règlement",
        "mode règlement",
        "statut",
        "payer",
        "action",
        "supprimer",
        "valider",
        "régler",
        "ajouter",
        "entretien",
        "demande",
        "service"
    ]

    return [
        c for c in chunks
        if any(k in c.lower() for k in keywords)
    ]

input_file = "guide_utilisation_v4.txt"  # RAG-optimized procedures v4.0

print("=" * 60)
print("Assistant ERP - Transport & Logistique (LOCAL)")
print("=" * 60)

# Use RAG indexer for optimized document
print("Indexing RAG-optimized document...")
indexer = RAGIndexer()
chunks = indexer.index_document(input_file)

print("Creating embeddings with Llama...")
# Use Llama embeddings for French text
from rag.embeddings import embed_texts
doc_embeddings = embed_texts([chunk['content'] for chunk in indexer.chunks])
print(" Embeddings ready")

print("\nAssistant ERP prêt ! (tapez 'quit')\n")

while True:
    question = input("Question: ").strip()
    if question.lower() == "quit":
        assistant.show_stats()
        break
    elif question.lower() == "stats":
        assistant.show_stats()
        continue
    elif question.lower().startswith("debug "):
        test_question = question[6:]  # Remove "debug "
        intent = classify_intent(test_question)
        print(f"🎯 Intent: {intent['action']} | Module: {intent['modules']}")
        
        match, debug_info = check_faq_debug(test_question, intent)
        if match:
            print("\n📚 FAQ Answer:")
            print(match['answer'])
        else:
            print("\n❌ No FAQ match found")
        print("\n" + "=" * 60)
        continue

    q = question.lower()
    
    # Classify intent for better routing
    intent = classify_intent(question)
    print(f"🎯 Intent: {intent['action']} | Module: {intent['modules']}")

    # Check FAQ first with intent
    faq_result = check_faq(question, intent)
    
    # Debug info
    print(f"FAQ result: {faq_result is not None}")
    if faq_result:
        print(f"FAQ module: {faq_result.get('module', 'N/A')}")
    
    # TEMPORARY: Force AI test for specific question
    if "pneus" in question.lower():
        print("⚠️ Forcing AI test for 'pneus' question")
        faq_result = None  # Skip FAQ, force AI
        
    if faq_result:
        print("\n📚 FAQ trouvée:")
        print(faq_result['answer'])
        assistant.log_question(question, faq_result['answer'], 'faq', 0.1)
        print("\n" + "=" * 60)
        continue

    # ---- ROUTING ----
    if "créer" in q and "règlement" in q:
        mask = [
            ("saisie règlement" in c.lower())
            or ("pour créer un règlement" in c.lower())
            or ("facture validée" in c.lower())
            for c in chunks
        ]
    elif "liste" in q and "règlement" in q:
        mask = [
            ("liste des règlements" in c.lower())
            or ("gestion de la trésorerie" in c.lower())
            for c in chunks
        ]
    elif any(word in q for word in ["regler", "règlement", "paiement"]) and "facture" in q:
        mask = [
            ("facture" in c.lower())
            or ("règlement" in c.lower())
            or ("paiement" in c.lower())
            or ("action" in c.lower())
            for c in chunks
        ]
    elif "demande" in q and "service" in q:
        mask = [
            ("demande" in c.lower())
            or ("service" in c.lower())
            or ("entretien" in c.lower())
            for c in chunks
        ]
    else:
        mask = [True] * len(chunks)

    # Apply mask to BOTH chunks and embeddings
    filtered_chunks = [c for c, m in zip(chunks, mask) if m]
    filtered_embeddings = doc_embeddings[mask]

    # Safety net
    if len(filtered_chunks) < 3:
        filtered_chunks = chunks
        filtered_embeddings = doc_embeddings

    # Use RAG indexer search instead of traditional retrieval
    docs = indexer.search(question, k=3)
    
    # Convert to content format for compatibility
    doc_contents = [doc['content'] for doc in docs]

    # Temporarily disable procedural filtering to get AI working
    # docs = filter_procedural_chunks(docs)

    # # HARD safety net
    # if not docs:
    #     print("\n IA → pas de procédure trouvée → fallback ERP\n")
    #     print(fallback_rules("", question))
    #     continue
    
    context = "\n---\n".join(doc_contents)
    
    # Use RAG response generator with Llama for better answers
    print("\n🤖 Generating RAG-optimized response with Llama...")
    from rag.response_generator import generate_rag_response
    rag_answer = generate_rag_response(docs, question)
    assistant.log_question(question, rag_answer, 'rag', 0.1)
    print(rag_answer)
    print("\n" + "=" * 60)
    continue
