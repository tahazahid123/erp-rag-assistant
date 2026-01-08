import re
from typing import Dict, Any

def extract_rag_content(content: str) -> Dict[str, Any]:
    """Extract structured content from RAG fiche."""
    
    # Extract fiche ID
    fiche_match = re.search(r'### FICHE (RAG-\d+):', content)
    fiche_id = fiche_match.group(1) if fiche_match else "Unknown"
    
    # Extract keywords
    keywords_match = re.search(r'\*\*Mots-clés RAG:\*\* `(.+?)`', content, re.DOTALL)
    keywords = []
    if keywords_match:
        keywords_text = keywords_match.group(1)
        keywords = [k.strip() for k in keywords_text.split('`, `')]
    
    # Extract problem
    problem_match = re.search(r'\*\*Problème Courant:\*\* (.+?)(?=\n\*\*|\n---|$)', content, re.DOTALL)
    problem = problem_match.group(1).strip() if problem_match else "Non spécifié"
    
    # Extract solution steps - simpler approach
    etapes = []
    solution_match = re.search(r'\*\*Solution:\*\*(.+?)(?=\n\*\*|\n---|$)', content, re.DOTALL)
    if solution_match:
        solution_text = solution_match.group(1).strip()
        
        # Find all numbered steps with first line of content
        lines = solution_text.split('\n')
        current_step = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this is a numbered step
            step_match = re.match(r'^\d+\.\s*\*\*(.+?):\*\*\s*(.+)', line)
            if step_match:
                # Step with content on same line
                step_label = step_match.group(1).strip()
                step_content = step_match.group(2).strip()
                etapes.append(f"{step_label}: {step_content}")
            else:
                # Check if this is just a step label
                step_label_match = re.match(r'^\d+\.\s*\*\*(.+?):?\*\*', line)
                if step_label_match:
                    current_step = step_label_match.group(1).strip()
                    etapes.append(current_step)
                elif current_step and line and not line.startswith('**') and not line.startswith('-'):
                    # This is content for the current step
                    # Add first meaningful content line
                    etapes[-1] = f"{current_step}: {line}"
                    current_step = None  # Don't add more content to this step
        
        # If no numbered steps, look for simple steps
        if not etapes:
            # Look for navigation patterns
            if '→' in solution_text:
                nav_match = re.search(r'`(.+?)` → `(.+?)`', solution_text)
                if nav_match:
                    etapes.append(f"Navigation: {nav_match.group(1)} → {nav_match.group(2)}")
            
            # Look for action patterns
            action_patterns = [
                r'`(.+?)`',
                r'\*\*(.+?)\*\*',
                r'Cliquer sur (.+)',
                r'Sélectionner (.+)',
                r'Choisir (.+)'
            ]
            
            for pattern in action_patterns:
                matches = re.findall(pattern, solution_text)
                for match in matches[:3]:  # Limit to 3 matches
                    if isinstance(match, tuple):
                        match = match[0] if match[0] else match[1]
                    if match and len(match) > 2:
                        etapes.append(match)
                if len(etapes) >= 4:  # Stop if we have enough steps
                    break
    
    # Extract module
    module_match = re.search(r'\*\*Module:\*\* (.+?)(?=\n\*\*|\n---|$)', content, re.DOTALL)
    module = module_match.group(1).strip() if module_match else "Non spécifié"
    
    # Extract prerequisites
    prereq_match = re.search(r'\*\*Prérequis:\*\* (.+?)(?=\n\*\*|\n---|$)', content, re.DOTALL)
    prereq = prereq_match.group(1).strip() if prereq_match else None
    
    # Extract impact
    impact_match = re.search(r'\*\*Impact:\*\* (.+?)(?=\n\*\*|\n---|$)', content, re.DOTALL)
    impact = impact_match.group(1).strip() if impact_match else None
    
    return {
        'fiche_id': fiche_id,
        'probleme': problem,
        'etapes': etapes,
        'module': module,
        'mots_cles': keywords,
        'prereq': prereq,
        'impact': impact
    }

def generate_rag_response(search_results: list, question: str) -> str:
    """Generate optimized response using RAG with Llama for French."""
    
    if not search_results:
        return """
[❌] Aucune solution trouvée

**Problème:** Question non documentée

**Étapes:**
→ Vérifier les termes utilisés
→ Consulter l'index général
→ Contacter le support technique

**Important:**
- Utiliser des mots-clés plus précis
- Consulter la table des matières
- Vérifier les modules concernés
"""
    
    # Get the best match
    best_match = search_results[0]
    content = best_match.get('content', '')
    match_type = best_match.get('match_type', 'semantic')
    score = best_match.get('score', 0.0)
    
    # Try to use Llama for intelligent response
    try:
        import ollama
        
        # Get the best match
        best_doc = search_results[0]
        context = best_doc.get('content', '')
        fiche_id = best_doc.get('fiche_id', 'Inconnue')
        
        # Create French prompt for Llama
        prompt = f"""Tu es un assistant ERP expert en français. 
Basé sur cette documentation technique:

{context}

Réponds à cette question d'utilisateur en français: "{question}"

Instructions:
- Sois clair et précis
- Utilise des étapes numérotées avec des flèches (→)
- Inclus les informations importantes (module, temps estimé)
- Sois professionnel mais accessible
- Réponds uniquement en français
"""
        
        # Generate response using Mistral
        response = ollama.generate(
            model='mistral',
            prompt=prompt,
            options={
                'temperature': 0.3,  # More deterministic responses
                'top_p': 0.9,
                'max_tokens': 500
            }
        )
        
        ai_response = response['response'].strip()
        
        # Format: response
        formatted_response = f"""[✅] Solution - FICHE {fiche_id}

{ai_response}

**Module:** {best_doc.get('module', 'Non spécifié')}
**Impact:** {best_doc.get('impact', 'Améliore l\'efficacité opérationnelle')}
"""
        
        return formatted_response
        
    except Exception as e:
        print(f"❌ Error using Llama, falling back to template: {e}")
        # Fallback to template-based response using extracted data
        return generate_template_response(search_results, question)

def generate_template_response(search_results: list, question: str) -> str:
    """Generate optimized response using RAG-optimized format."""
    
    if not search_results:
        return """
[❌] Aucune solution trouvée

**Problème:** Question non documentée

**Étapes:**
→ Vérifier les termes utilisés
→ Consulter l'index général
→ Contacter le support technique

**Important:**
- Utiliser des mots-clés plus précis
- Consulter la table des matières
- Vérifier les modules concernés
"""
    
    # Get the best match
    best_match = search_results[0]
    content = best_match.get('content', '')
    match_type = best_match.get('match_type', 'semantic')
    score = best_match.get('score', 0.0)
    
    # Extract structured content
    rag_data = extract_rag_content(content)
    
    # Format the response
    response = f"[✅] Solution - FICHE {rag_data['fiche_id']}\n\n"
    response += f"**Problème:** {rag_data['probleme']}\n\n"
    response += "**Étapes:**\n"
    
    # Add steps with "→" format
    for etape in rag_data['etapes']:
        if etape:
            response += f"→ {etape}\n"
    
    # Add important points
    response += "\n**Important:**\n"
    
    if rag_data['prereq']:
        response += f"- Prérequis: {rag_data['prereq']}\n"
    
    # Check for mandatory fields (marked with *)
    mandatory_fields = []
    for etape in rag_data['etapes']:
        if '*' in etape:
            # Extract fields with *
            fields = re.findall(r'(\w+\*)', etape)
            mandatory_fields.extend(fields)
    
    if mandatory_fields:
        response += "- Tous les champs avec (*) sont obligatoires\n"
    
    if rag_data['impact']:
        response += f"- Impact: {rag_data['impact']}\n"
    
    response += f"\n**Module:** {rag_data['module']}"
    
    return response

def format_response_with_context(context: str, question: str) -> str:
    """Fallback response formatter using context."""
    return f"""
[🔄] Solution basée sur le contexte disponible

**Problème:** {question}

**Étapes:**
→ Analyser le contexte fourni
→ Identifier les informations pertinentes
→ Appliquer la procédure décrite
→ Valider les résultats

**Important:**
- Le contexte peut être partiel
- Vérifier la cohérence des informations
- Adapter la procédure au cas spécifique

Contexte utilisé: {len(context)} caractères
"""

if __name__ == "__main__":
    # Test the improved response generator
    test_content = '''### FICHE RAG-003: AJOUTER UN NOUVEAU CLIENT
**Mots-clés RAG:** `nouveau client`, `ajouter client`

**Problème Courant:** Impossible de créer une demande de service car le client n'existe pas

**Solution:**
1. **Navigation:** Barre latérale → Paramètres → Clients
2. **Initialiser:** Cliquer sur "Ajouter client"
3. **Remplir formulaire:** Étiquette*, Entité, Catégorie, Statut
4. **Valider:** Sauvegarder pour créer la fiche client

**Module:** Paramètres → Clients
**Prérequis:** Droits de création client
**Impact:** Permet la création de demandes de service'''
    
    test_results = [{
        'content': test_content,
        'match_type': 'exact_keyword',
        'score': 5.0
    }]
    
    print("=== Test d'extraction améliorée ===")
    rag_data = extract_rag_content(test_content)
    print("Données extraites:")
    for key, value in rag_data.items():
        print(f"  {key}: {value}")
    
    print("\n=== Test de réponse formatée ===")
    response = generate_rag_response(test_results, "ajouter client")
    print(response)
