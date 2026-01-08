import os
import re

INTENT_RULES = {
    "01_system_overview": [
        "écran principal",
        "tableau de bord",
        "interface utilisateur",
        "menu principal",
        "navigation système"
    ],
    "02_access_navigation": [
        "connexion",
        "authentification",
        "mot de passe",
        "droits accès",
        "profil utilisateur"
    ],
    "03_master_data_setup": [
        "client",
        "fournisseur",
        "véhicule",
        "chauffeur",
        "produit",
        "tarif"
    ],
    "04_transport_order_lifecycle": [
        "bon commande",
        "ordre transport",
        "expédition",
        "livraison",
        "statut commande"
    ],
    "05_transport_planning_execution": [
        "planification",
        "optimisation tournée",
        "affectation véhicule",
        "ordonnancement",
        "feuille route"
    ],
    "06_billing_invoicing": [
        "facturation",
        "facture",
        "règlement",
        "paiement",
        "comptabilité client",
        "échéance"
    ],
    "07_monitoring_reporting": [
        "suivi",
        "tracking",
        "rapport",
        "indicateur performance",
        "tableau bord"
    ],
    "08_errors_troubleshooting": [
        "erreur",
        "anomalie",
        "incident",
        "diagnostic",
        "résolution problème"
    ],
    "09_faq_user_scenarios": [
        "question fréquente",
        "cas usage",
        "scénario",
        "aide utilisateur",
        "procédure"
    ]
}

def split_by_intent(input_file, output_dir):
    """Split content by intent using keyword rules."""
    with open(input_file, 'r', encoding='utf-8') as file:
        content = file.read()
    
    os.makedirs(output_dir, exist_ok=True)
    
    for intent, keywords in INTENT_RULES.items():
        # Find sections containing any keyword for this intent
        sections = []
        lines = content.split('\n')
        current_section = []
        section_has_keyword = False
        
        for line in lines:
            current_section.append(line)
            
            # Check if line contains any keyword for this intent
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in keywords):
                section_has_keyword = True
            
            # Split on major section breaks
            if line.strip() and (line[0].isupper() or line.startswith('===') or line.startswith('---')):
                if section_has_keyword and current_section:
                    sections.append('\n'.join(current_section[:-1]))  # Exclude current line
                current_section = [line]
                section_has_keyword = False
        
        # Add final section if it has keywords
        if section_has_keyword and current_section:
            sections.append('\n'.join(current_section))
        
        # Write sections to file
        if sections:
            output_file = os.path.join(output_dir, f"{intent}.txt")
            with open(output_file, 'w', encoding='utf-8') as file:
                file.write('\n\n=== SECTION BREAK ===\n\n'.join(sections))

if __name__ == "__main__":
    split_by_intent("raw_guide.txt", "docs")
