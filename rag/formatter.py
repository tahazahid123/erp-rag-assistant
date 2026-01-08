import subprocess
import re

def validate_response(response: str) -> bool:
    """Validate that response contains ERP-relevant content."""
    if not response or len(response.strip()) < 20:
        return False
    
    # Check for minimum ERP keywords (reduced threshold)
    erp_keywords = ['menu', 'cliquer', 'sélectionner', 'accéder', 'module', 'procédure']
    keyword_count = sum(1 for keyword in erp_keywords if keyword.lower() in response.lower())
    
    # More permissive validation
    if keyword_count >= 1 or len(response.split()) >= 15:
        return True
    
    # Check for ERP format
    if not any(sign in response for sign in ['📍', '✍️', '⚠️']):
        # Allow if has structured numbering
        if not re.search(r'\d+\.', response):
            return False
    
    # Reject generic phrases
    generic_phrases = ['je ne sais pas', 'en tant qu\'ia', 'en général', 'désolé']
    if any(phrase in response.lower() for phrase in generic_phrases):
        return False
    
    # Language check (primarily French)
    french_words = ['le', 'de', 'et', 'à', 'les', 'pour', 'dans', 'avec', 'par', 'sur']
    english_words = ['the', 'and', 'to', 'of', 'in', 'with', 'for', 'on', 'at']
    
    french_count = sum(1 for word in french_words if f' {word} ' in f' {response.lower()} ')
    english_count = sum(1 for word in english_words if f' {word} ' in f' {response.lower()} ')
    
    if english_count > french_count:
        return False
    
    return True

def cleanup_response(response: str) -> str:
    """Clean up AI response formatting."""
    if not response:
        return response
    
    # Remove generic AI boilerplate
    boilerplate_patterns = [
        r'En tant qu\'IA[^.]*\.',
        r'Je suis[^.]*\.',
        r'En général[^.]*\.',
        r'Pour résumer[^.]*\.',
    ]
    
    for pattern in boilerplate_patterns:
        response = re.sub(pattern, '', response, flags=re.IGNORECASE)
    
    # Fix common formatting issues
    response = re.sub(r'\s+', ' ', response)  # Multiple spaces
    response = re.sub(r'\n\s*\n', '\n\n', response)  # Multiple newlines
    
    # Ensure proper ERP format
    if '📍' not in response:
        response = '📍 Où aller\n' + response.strip()
    
    return response.strip()

def classify_intent(question: str) -> dict:
    """Classify user intent and ERP module."""
    q = question.lower()
    
    # Intent detection
    intent_patterns = {
        'create': ['créer', 'ajouter', 'nouveau', 'générer', 'enregistrer'],
        'view': ['voir', 'liste', 'afficher', 'consulter', 'montrer', 'trouver'],
        'edit': ['modifier', 'changer', 'mettre à jour', 'éditer', 'actualiser'],
        'delete': ['supprimer', 'effacer', 'retirer', 'enlever'],
        'procedure': ['comment', 'étapes', 'procédure', 'faire', 'réaliser'],
        'troubleshoot': ['erreur', 'problème', 'blocage', 'dysfonctionnement', 'panne']
    }
    
    # Module detection
    module_patterns = {
        'facture': ['facture', 'facturation', 'invoice'],
        'règlement': ['règlement', 'paiement', 'payment', 'regler'],
        'service': ['service', 'demande', 'intervention'],
        'client': ['client', 'customer', 'tiers'],
        'véhicule': ['véhicule', 'voiture', 'camion', 'automobile'],
        'transport': ['transport', 'tournée', 'itinéraire', 'livraison', 'expédition', 'planifier'],
        'stock': ['stock', 'inventaire', 'produit', 'article'],
        'commande': ['commande', 'ordre', 'bon de commande'],
        'chauffeur': ['chauffeur', 'conducteur', 'driver']
    }
    
    # Detect intents
    detected_intents = []
    for intent, keywords in intent_patterns.items():
        if any(keyword in q for keyword in keywords):
            detected_intents.append(intent)
    
    # Detect modules
    detected_modules = []
    for module, keywords in module_patterns.items():
        if any(keyword in q for keyword in keywords):
            detected_modules.append(module)
    
    # Determine primary action
    action = 'procedure'  # default
    if 'create' in detected_intents:
        action = 'create'
    elif 'view' in detected_intents:
        action = 'view'
    elif 'edit' in detected_intents:
        action = 'edit'
    elif 'delete' in detected_intents:
        action = 'delete'
    elif 'troubleshoot' in detected_intents:
        action = 'troubleshoot'
    
    return {
        'intents': detected_intents,
        'modules': detected_modules,
        'action': action
    }

def generate_erp_response(context: str, question: str) -> str:
    """Génère une réponse ERP structurée basée sur le contexte."""
    
    # Analyser la question pour déterminer le module
    q = question.lower()
    
    # ADD VEHICLE CATEGORIES HERE
    if any(word in q for word in ["pneus", "véhicule", "voiture", "camion", "moteur"]):
        module = "Véhicules"
        steps = [
            "Accéder au module Véhicules",
            "Sélectionner le véhicule concerné",
            "Accéder à l'onglet 'Équipements' ou 'Pneus'",
            "Enregistrer les informations techniques",
            "Sauvegarder les modifications"
        ]
        blocks = ["Véhicule non trouvé", "Données techniques manquantes", "Permissions insuffisantes"]
    
    elif 'facture' in q:
        module = "Factures"
        steps = [
            "Accéder au module Factures dans le menu",
            "Cliquer sur 'Créer facture'", 
            "Sélectionner le client et les produits/services",
            "Vérifier les montants et taxes",
            "Valider et enregistrer la facture"
        ]
        blocks = ["Client non trouvé", "Numéro facture déjà existant", "Autorisations insuffisantes"]
        
    elif 'règlement' in q or 'paiement' in q:
        module = "Règlements"
        steps = [
            "Aller dans le module Règlements",
            "Sélectionner la facture à régler",
            "Choisir le mode de paiement",
            "Saisir le montant et la date",
            "Valider le règlement"
        ]
        blocks = ["Facture non trouvée", "Solde insuffisant", "Compte bloqué"]
        
    elif 'demande' in q and 'service' in q:
        module = "Services"
        steps = [
            "Accéder au module Services",
            "Cliquer sur 'Nouvelle demande'",
            "Remplir le formulaire de demande",
            "Assigner la demande si nécessaire",
            "Sauvegarder et suivre la demande"
        ]
        blocks = ["Type de service non défini", "Véhicule non disponible", "Permissions manquantes"]
        
    else:
        module = "Menu principal"
        steps = [
            "Identifier le module concerné",
            "Accéder au menu approprié", 
            "Suivre la procédure standard",
            "Valider les informations",
            "Confirmer l'opération"
        ]
        blocks = ["Module non trouvé", "Droits insuffisants", "Données manquantes"]
    
    # Créer la réponse structurée
    response = f"""📍 Où aller
Menu principal → {module}

✍️ Quoi faire
"""
    
    for i, step in enumerate(steps, 1):
        response += f"{i}. {step}\n"
    
    response += "\n⚠️ Blocages fréquents\n"
    for block in blocks:
        response += f"- {block}\n"
    
    return response

def erp_prompt(context: str, question: str):
    return f"""Question: {question}

Guide ERP:
{context[:1000]}

Réponds en français avec les étapes à suivre."""

def format_erp_response(answer: str) -> str:
    """Formate la réponse de l'IA en format ERP structuré."""
    if not answer:
        return None
    
    # Nettoyer la réponse
    answer = answer.replace('Question:', '').replace('Guide ERP:', '').replace('Réponds en français', '')
    lines = answer.split('\n')
    lines = [line.strip() for line in lines if line.strip() and len(line) > 5]
    
    # Détecter le module depuis la réponse
    module = "Module concerné"
    for line in lines:
        if 'facture' in line.lower():
            module = "Factures"
            break
        elif 'règlement' in line.lower() or 'paiement' in line.lower():
            module = "Règlements"
            break
        elif 'service' in line.lower():
            module = "Services"
            break
    
    # Créer le format ERP
    formatted = f"""📍 Où aller
Menu principal → {module}

✍️ Quoi faire
"""
    
    # Extraire les étapes de la réponse IA
    step_count = 0
    for line in lines:
        if any(keyword in line.lower() for keyword in ['cliquez', 'allez', 'sélectionnez', 'choisissez', 'saisissez', 'validez']):
            step_count += 1
            if step_count <= 5:
                formatted += f"{step_count}. {line[:70]}...\n"
    
    # Si pas assez d'étapes, ajouter des étapes par défaut
    if step_count < 3:
        if module == "Factures":
            formatted += "1. Accéder au module Factures\n"
            formatted += "2. Cliquer sur 'Créer facture'\n"
            formatted += "3. Remplir les informations\n"
        elif module == "Règlements":
            formatted += "1. Aller dans le module Règlements\n"
            formatted += "2. Sélectionner la facture\n"
            formatted += "3. Choisir le mode de paiement\n"
        else:
            formatted += "1. Accéder au module approprié\n"
            formatted += "2. Suivre la procédure\n"
            formatted += "3. Valider l'opération\n"
    
    formatted += """⚠️ Blocages fréquents
- Droits d'accès insuffisants
- Données manquantes
- Erreur de saisie"""
    
    return formatted

def ollama_generate(prompt: str, model="mistral"):
    try:
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=300  # 5 minutes - let server handle it
        )

        output = result.stdout.strip()

        # Only reject if truly empty
        if not output:
            return None

        return output

    except Exception as e:
        print(f"Ollama error: {e}")
        return None


def fallback_rules(context: str, question: str) -> str:
    """Deterministic fallback (NO AI)."""
    text = context.lower()

    if "liste des règlements" in text:
        return """
 Où aller
Menu → Gestion de la trésorerie → Liste des règlements

 Quoi faire
- Ouvrir le menu latéral
- Cliquer sur Gestion de la trésorerie
- Sélectionner Liste des règlements

 Blocages fréquents
- Droits utilisateur insuffisants
- Aucun règlement enregistré
"""

    return """
 Où aller
Information non trouvée

 Quoi faire
- Vérifier les droits d'accès
- Rechercher avec d'autres mots-clés

 Blocages fréquents
- Données absentes du guide
"""
