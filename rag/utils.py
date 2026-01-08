import json
import time
from functools import wraps
from typing import Dict, List, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# FAQ Dictionary for common ERP questions
FAQ = {
    "comment créer une facture": {
        "answer": """📍 Où aller
Menu → Factures → Créer facture

✍️ Quoi faire
1. Cliquer sur 'Créer facture'
2. Sélectionner le client
3. Ajouter les produits/services
4. Vérifier les montants et taxes
5. Valider la facture

⚠️ Blocages fréquents
- Client non trouvé
- Droits insuffisants
- Numéro facture déjà utilisé""",
        "keywords": ["créer", "facture", "nouvelle"],
        "module": "Factures"
    },
    "enregistrer un règlement": {
        "answer": """📍 Où aller
Menu → Règlements → Nouveau règlement

✍️ Quoi faire
1. Sélectionner la facture à régler
2. Choisir le mode de paiement
3. Saisir le montant et la date
4. Ajouter les informations bancaires si nécessaire
5. Valider le règlement

⚠️ Blocages fréquents
- Facture non trouvée
- Solde insuffisant
- Compte bloqué""",
        "keywords": ["règlement", "paiement", "enregistrer"],
        "module": "Règlements"
    },
    "liste des règlements": {
        "answer": """📍 Où aller
Menu → Règlements → Liste règlements

✍️ Quoi faire
1. Accéder au module Règlements
2. Consulter la liste des règlements enregistrés
3. Utiliser les filtres par date ou statut
4. Exporter la liste si nécessaire

⚠️ Blocages fréquents
- Aucun règlement trouvé
- Filtres trop restrictifs
- Permissions d'accès manquantes""",
        "keywords": ["liste", "règlement", "consulter", "voir"],
        "module": "Règlements"
    },
    "ajouter une demande de service": {
        "answer": """📍 Où aller
Menu → Services → Nouvelle demande

✍️ Quoi faire
1. Cliquer sur 'Nouvelle demande'
2. Remplir le formulaire de demande
3. Sélectionner le type de service
4. Assigner la demande si nécessaire
5. Sauvegarder et suivre la demande

⚠️ Blocages fréquents
- Type de service non défini
- Véhicule non disponible
- Permissions manquantes""",
        "keywords": ["demande", "service", "ajouter"],
        "module": "Services"
    },
    "modifier un client": {
        "answer": """📍 Où aller
Menu → Clients → Liste clients

✍️ Quoi faire
1. Rechercher le client à modifier
2. Cliquer sur 'Modifier'
3. Mettre à jour les informations
4. Vérifier les coordonnées
5. Sauvegarder les modifications

⚠️ Blocages fréquents
- Client non trouvé
- Droits de modification insuffisants
- Informations obligatoires manquantes""",
        "keywords": ["modifier", "client", "changer"],
        "module": "Clients"
    },
    "liste des factures": {
        "answer": """📍 Où aller
Menu → Factures → Liste factures

✍️ Quoi faire
1. Accéder au module Factures
2. Utiliser les filtres si nécessaire
3. Consulter la liste des factures
4. Exporter si besoin

⚠️ Blocages fréquents
- Aucune facture trouvée
- Filtres trop restrictifs
- Permissions d'accès manquantes""",
        "keywords": ["liste", "facture", "voir"],
        "module": "Factures"
    },
    "créer un véhicule": {
        "answer": """📍 Où aller
Menu → Véhicules → Ajouter véhicule

✍️ Quoi faire
1. Cliquer sur 'Ajouter véhicule'
2. Remplir la fiche véhicule
3. Ajouter les informations techniques
4. Saisir les informations d'assurance
5. Valider la création

⚠️ Blocages fréquents
- Immatriculation déjà existante
- Informations techniques manquantes
- Droits de création insuffisants""",
        "keywords": ["créer", "véhicule", "ajouter"],
        "module": "Véhicules"
    },
    "suivre une expédition": {
        "answer": """📍 Où aller
Menu → Transport → Suivi expéditions

✍️ Quoi faire
1. Entrer le numéro d'expédition
2. Consulter le statut actuel
3. Vérifier les étapes de livraison
4. Contacter le chauffeur si nécessaire

⚠️ Blocages fréquents
- Numéro d'expédition invalide
- Informations GPS non disponibles
- Expédition non trouvée""",
        "keywords": ["suivre", "expédition", "tracking"],
        "module": "Transport"
    },
    "gérer le stock": {
        "answer": """📍 Où aller
Menu → Stock → Gestion stock

✍️ Quoi faire
1. Consulter les niveaux de stock actuels
2. Identifier les produits en rupture
3. Planifier les réapprovisionnements
4. Mettre à jour les quantités

⚠️ Blocages fréquents
- Inventaire non synchronisé
- Produits non trouvés
- Quantités incorrectes""",
        "keywords": ["stock", "inventaire", "gérer"],
        "module": "Stock"
    },
    "valider une commande": {
        "answer": """📍 Où aller
Menu → Commandes → À valider

✍️ Quoi faire
1. Sélectionner la commande à valider
2. Vérifier les informations client
3. Contrôler les produits et quantités
4. Calculer les frais de port
5. Valider la commande

⚠️ Blocages fréquents
- Commande déjà validée
- Produits en rupture de stock
- Client non solvable""",
        "keywords": ["valider", "commande", "confirmer"],
        "module": "Commandes"
    },
    "imprimer un rapport": {
        "answer": """📍 Où aller
Menu → Rapports → Sélectionner rapport

✍️ Quoi faire
1. Choisir le type de rapport
2. Définir la période
3. Sélectionner les filtres
4. Prévisualiser le rapport
5. Imprimer ou exporter

⚠️ Blocages fréquents
- Aucune donnée pour la période
- Permissions d'impression manquantes
- Format d'impression non supporté""",
        "keywords": ["imprimer", "rapport", "exporter"],
        "module": "Rapports"
    },
    "planifier une tournée": {
        "answer": """📍 Où aller
Menu → Transport → Planification tournées

✍️ Quoi faire
1. Sélectionner les livraisons à planifier
2. Optimiser l'itinéraire automatiquement
3. Assigner les chauffeurs et véhicules
4. Valider la tournée
5. Envoyer les instructions aux chauffeurs

⚠️ Blocages fréquents
- Aucun chauffeur disponible
- Véhicules en maintenance
- Adresses de livraison incorrectes""",
        "keywords": ["planifier", "tournée", "itinéraire", "livraison"],
        "module": "Transport"
    }
}

# Initialize TF-IDF vectorizer for semantic matching
_tfidf_vectorizer = None
_faq_vectors = None

def _initialize_tfidf():
    """Initialize TF-IDF vectorizer for FAQ semantic matching."""
    global _tfidf_vectorizer, _faq_vectors
    
    if _tfidf_vectorizer is None:
        _tfidf_vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),  # Bigrams for better semantic matching
            stop_words=None,     # Keep all words for French
            lowercase=True,
            min_df=1,
            max_df=0.8
        )
        
        # Prepare FAQ texts for vectorization
        faq_texts = []
        for faq_key, faq_data in FAQ.items():
            # Combine question and keywords for better matching
            text = f"{faq_key} {' '.join(faq_data['keywords'])} {faq_data['module']}"
            faq_texts.append(text)
        
        # Fit and transform
        _faq_vectors = _tfidf_vectorizer.fit_transform(faq_texts)

def check_faq(question: str, intent: Optional[Dict] = None) -> Optional[Dict]:
    """Improved FAQ matching with semantic similarity and module filtering."""
    _initialize_tfidf()
    
    q = question.lower().strip()
    
    # Exact match first
    if q in FAQ:
        return FAQ[q]
    
    # Module filtering if intent provided
    candidate_faqs = list(FAQ.items())
    if intent and intent.get('modules'):
        detected_modules = intent['modules']
        # Filter FAQs by module
        candidate_faqs = [
            (k, v) for k, v in FAQ.items()
            if any(module.lower() in v['module'].lower() for module in detected_modules)
        ]
    
    # If no module-specific FAQs, fall back to all FAQs
    if not candidate_faqs:
        candidate_faqs = list(FAQ.items())
    
    # Semantic similarity matching
    question_vector = _tfidf_vectorizer.transform([q])
    
    best_match = None
    best_score = 0
    debug_info = []
    
    for idx, (faq_key, faq_data) in enumerate(candidate_faqs):
        # Get the original index for vector lookup
        original_idx = list(FAQ.keys()).index(faq_key)
        
        # Calculate semantic similarity
        similarity = cosine_similarity(question_vector, _faq_vectors[original_idx:original_idx+1])[0][0]
        
        # Keyword bonus (reduced weight)
        keyword_bonus = 0
        for keyword in faq_data["keywords"]:
            if keyword in q:
                keyword_bonus += 0.1
        
        # Module bonus
        module_bonus = 0
        if intent and intent.get('modules'):
            if any(module.lower() in faq_data['module'].lower() for module in intent['modules']):
                module_bonus = 0.2
        
        # Combined score
        total_score = similarity + keyword_bonus + module_bonus
        
        debug_info.append({
            'faq': faq_key,
            'similarity': similarity,
            'keyword_bonus': keyword_bonus,
            'module_bonus': module_bonus,
            'total_score': total_score
        })
        
        # Higher threshold for fuzzy matches - much higher to force RAG
        if total_score > best_score and total_score >= 0.8:  # Increased to 0.8
            best_score = total_score
            best_match = faq_data
    
    # Debug logging (can be toggled)
    if best_match and best_score < 0.5:  # Low confidence match
        print(f"🔍 Low confidence FAQ match: {best_score:.2f}")
    
    return best_match

def check_faq_debug(question: str, intent: Optional[Dict] = None) -> tuple:
    """Debug version of FAQ matching with detailed logging."""
    _initialize_tfidf()
    
    q = question.lower().strip()
    
    # Module filtering
    candidate_faqs = list(FAQ.items())
    if intent and intent.get('modules'):
        detected_modules = intent['modules']
        candidate_faqs = [
            (k, v) for k, v in FAQ.items()
            if any(module.lower() in v['module'].lower() for module in detected_modules)
        ]
    
    print(f"\n🔍 FAQ DEBUG for '{question}':")
    print(f"📍 Detected modules: {intent.get('modules', [])}")
    print(f"📍 Candidate FAQs: {len(candidate_faqs)}")
    print()
    
    # Semantic similarity matching
    question_vector = _tfidf_vectorizer.transform([q])
    
    best_match = None
    best_score = 0
    debug_info = []
    
    for idx, (faq_key, faq_data) in enumerate(candidate_faqs):
        original_idx = list(FAQ.keys()).index(faq_key)
        similarity = cosine_similarity(question_vector, _faq_vectors[original_idx:original_idx+1])[0][0]
        
        keyword_bonus = 0
        for keyword in faq_data["keywords"]:
            if keyword in q:
                keyword_bonus += 0.1
        
        module_bonus = 0
        if intent and intent.get('modules'):
            if any(module.lower() in faq_data['module'].lower() for module in intent['modules']):
                module_bonus = 0.2
        
        total_score = similarity + keyword_bonus + module_bonus
        
        status = "✅" if total_score >= 0.3 else "❌"
        print(f"{status} {idx+1}. '{faq_key}' - Score: {total_score:.3f}")
        print(f"   Similarity: {similarity:.3f} | Keywords: {keyword_bonus:.1f} | Module: {module_bonus:.1f}")
        print(f"   Module: {faq_data['module']}")
        
        debug_info.append({
            'faq': faq_key,
            'similarity': similarity,
            'keyword_bonus': keyword_bonus,
            'module_bonus': module_bonus,
            'total_score': total_score,
            'module': faq_data['module']
        })
        
        if total_score > best_score and total_score >= 0.3:
            best_score = total_score
            best_match = faq_data
    
    if best_match:
        print(f"\n✅ SELECTED: Best match with score {best_score:.3f}")
    else:
        print(f"\n❌ NO MATCH: All scores below threshold (0.3)")
    
    return best_match, debug_info

def add_faq_entry(question: str, answer: str, keywords: List[str], module: str):
    """Add new FAQ entry dynamically."""
    FAQ[question.lower()] = {
        "answer": answer,
        "keywords": keywords,
        "module": module
    }
    # Reset TF-IDF to include new entry
    global _tfidf_vectorizer, _faq_vectors
    _tfidf_vectorizer = None
    _faq_vectors = None

# Performance monitoring
class ERPAssistant:
    def __init__(self):
        self.stats = {
            'total_questions': 0,
            'ai_success': 0,
            'ai_failure': 0,
            'fallback_used': 0,
            'faq_used': 0,
            'response_times': [],
            'avg_response_time': 0,
            'success_rate': 0
        }
        self.conversation_log = []
    
    def log_question(self, question: str, response: str, source: str, duration: float):
        """Record conversation with timing."""
        self.stats['total_questions'] += 1
        self.stats['response_times'].append(duration)
        
        if source == 'ai':
            self.stats['ai_success'] += 1
        elif source == 'fallback':
            self.stats['fallback_used'] += 1
        elif source == 'faq':
            self.stats['faq_used'] += 1
        else:
            self.stats['ai_failure'] += 1
        
        # Update calculated stats
        self.calculate_stats()
        
        # Log conversation
        self.conversation_log.append({
            'timestamp': time.time(),
            'question': question,
            'response': response,
            'source': source,
            'duration': duration
        })
    
    def calculate_stats(self):
        """Update calculated statistics."""
        if self.stats['response_times']:
            self.stats['avg_response_time'] = sum(self.stats['response_times']) / len(self.stats['response_times'])
        
        if self.stats['total_questions'] > 0:
            successful = self.stats['ai_success'] + self.stats['faq_used']
            self.stats['success_rate'] = (successful / self.stats['total_questions']) * 100
    
    def show_stats(self):
        """Display formatted statistics."""
        print("\n" + "="*50)
        print("📊 STATISTIQUES ASSISTANT ERP")
        print("="*50)
        print(f"Questions totales: {self.stats['total_questions']}")
        print(f"Succès IA: {self.stats['ai_success']}")
        print(f"FAQ utilisées: {self.stats['faq_used']}")
        print(f"Fallbacks: {self.stats['fallback_used']}")
        print(f"Échecs IA: {self.stats['ai_failure']}")
        print(f"Taux de succès: {self.stats['success_rate']:.1f}%")
        print(f"Temps moyen: {self.stats['avg_response_time']:.2f}s")
        print("="*50)
    
    def export_stats(self, filename="stats.json"):
        """Export statistics to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, indent=2, ensure_ascii=False)
        
        with open(filename.replace('.json', '_log.json'), 'w', encoding='utf-8') as f:
            json.dump(self.conversation_log, f, indent=2, ensure_ascii=False)

# Performance decorator
def track_performance(func):
    """Decorator to track function execution time."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        duration = time.time() - start
        
        # Store duration in result if it's a tuple
        if isinstance(result, tuple) and len(result) == 2:
            return result[0], duration
        return result
    return wrapper

# Global assistant instance
assistant = ERPAssistant()
