import re
import json
from typing import List, Dict, Any

class RAGIndexer:
    """Index RAG-optimized document with metadata extraction."""
    
    def __init__(self):
        self.chunks = []
        self.metadata = []
        self.keyword_index = {}
    
    def index_document(self, file_path: str):
        """Index the RAG-optimized document."""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split by --- (triple tiret) pour séparer les fiches
        sections = re.split(r'\n---\n', content)
        
        for section in sections:
            section = section.strip()
            if not section or not section.startswith('### FICHE RAG-'):
                continue
            
            # Extract metadata
            fiche_match = re.search(r'### FICHE (RAG-\d+): (.+)', section)
            if not fiche_match:
                continue
            
            fiche_id = fiche_match.group(1)
            title = fiche_match.group(2)
            
            # Extract keywords
            keywords_match = re.search(r'\*\*Mots-clés RAG:\*\* `(.+?)`', section, re.DOTALL)
            keywords = keywords_match.group(1).split('`, `') if keywords_match else []
            
            # Extract module
            module_match = re.search(r'\*\*Module:\*\* (.+)', section)
            module = module_match.group(1) if module_match else "Non spécifié"
            
            # Extract problem
            problem_match = re.search(r'\*\*Problème Courant:\*\* (.+)', section)
            problem = problem_match.group(1) if problem_match else ""
            
            # Extract type
            type_match = re.search(r'\*\*Prérequis:\*\* (.+)', section)
            fiche_type = type_match.group(1) if type_match else "solution"
            
            # Create chunk
            chunk = {
                'content': section,
                'fiche_id': fiche_id,
                'title': title,
                'keywords': [k.strip() for k in keywords],
                'module': module,
                'problem': problem,
                'type': fiche_type
            }
            
            self.chunks.append(chunk)
            self.metadata.append(chunk)
            
            # Build keyword index
            for keyword in chunk['keywords']:
                if keyword not in self.keyword_index:
                    self.keyword_index[keyword] = []
                self.keyword_index[keyword].append(chunk)
        
        print(f"✓ Indexed {len(self.chunks)} RAG fiches")
        return self.chunks
    
    def extract_keywords_from_question(self, question: str) -> List[str]:
        """Extract keywords from user question."""
        # Remove common words and extract meaningful terms
        question_lower = question.lower()
        
        # Common French stop words
        stop_words = {
            'je', 'tu', 'il', 'elle', 'nous', 'vous', 'ils', 'elles',
            'le', 'la', 'les', 'de', 'du', 'des', 'à', 'au', 'aux',
            'un', 'une', 'et', 'ou', 'mais', 'donc', 'car', 'si',
            'pour', 'avec', 'sans', 'sur', 'dans', 'par', 'pour',
            'est', 'sont', 'être', 'avoir', 'faire', 'aller', 'voir',
            'comment', 'quoi', 'où', 'quand', 'combien', 'pourquoi'
        }
        
        # Extract meaningful words
        words = re.findall(r'\b\w+\b', question_lower)
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Extract compound terms
        compound_terms = []
        
        # Look for common patterns
        if 'ajouter' in question_lower and 'véhicule' in question_lower:
            compound_terms.append('ajouter véhicule')
        if 'facturer' in question_lower and 'client' in question_lower:
            compound_terms.append('facturer client')
        if 'connexion' in question_lower or 'connecter' in question_lower:
            compound_terms.append('connexion')
        if 'tableau' in question_lower and 'bord' in question_lower:
            compound_terms.append('tableau de bord')
        
        # Combine keywords and compound terms
        all_keywords = list(set(keywords + compound_terms))
        
        return all_keywords
    
    def search(self, query: str, k: int = 3) -> List[Dict[str, Any]]:
        """Enhanced search with keyword extraction and semantic matching."""
        query_lower = query.lower()
        
        # Extract keywords from question
        query_keywords = self.extract_keywords_from_question(query)
        print(f"🔍 Keywords extracted: {query_keywords}")
        
        scored_chunks = []
        
        # 1. Recherche exacte dans les "Mots-clés RAG"
        exact_matches = []
        for keyword, chunks in self.keyword_index.items():
            if any(qk in keyword.lower() for qk in query_keywords):
                for chunk in chunks:
                    exact_matches.append((chunk, 3.0))  # High score for exact match
        
        # 2. Recherche sémantique dans le contenu des fiches
        for chunk in self.chunks:
            score = 0.0
            chunk_text = chunk['content'].lower()
            
            # Keyword matching in content
            for qk in query_keywords:
                if qk in chunk_text:
                    score += 1.5
            
            # Module matching
            if any(word in chunk['module'].lower() for word in query_keywords):
                score += 1.0
            
            # Problem matching
            if chunk['problem']:
                problem_words = re.findall(r'\b\w+\b', chunk['problem'].lower())
                for qk in query_keywords:
                    if qk in problem_words:
                        score += 1.0
            
            # Title matching
            if any(word in chunk['title'].lower() for word in query_keywords):
                score += 0.5
            
            if score > 0:
                scored_chunks.append((chunk, score))
        
        # 3. Combiner les résultats avec priorité
        scored_chunks.extend(exact_matches)
        
        # Sort by score and return top k
        scored_chunks.sort(key=lambda x: x[1], reverse=True)
        
        # Remove duplicates and return top k
        seen = set()
        results = []
        for chunk, score in scored_chunks:
            if chunk['fiche_id'] not in seen:
                seen.add(chunk['fiche_id'])
                results.append({
                    **chunk,
                    'score': score,
                    'match_type': 'exact_keyword' if score >= 3.0 else 'semantic'
                })
                if len(results) >= k:
                    break
        
        # 4. Si aucun match, chercher dans les sections "Flux" ou "Dépannage"
        if not results:
            for chunk in self.chunks:
                if any(term in chunk['content'].lower() for term in ['flux', 'dépannage', 'procédure']):
                    results.append({
                        **chunk,
                        'score': 0.5,
                        'match_type': 'general'
                    })
                    if len(results) >= k:
                        break
        
        return results
    
    def get_chunk_by_id(self, fiche_id: str) -> Dict[str, Any]:
        """Get chunk by fiche ID."""
        for chunk in self.chunks:
            if chunk['fiche_id'] == fiche_id:
                return chunk
        return None

def create_rag_embeddings(indexer: RAGIndexer):
    """Create embeddings from RAG chunks."""
    from rag.embeddings import embed_texts
    
    # Extract just the content for embeddings
    contents = [chunk['content'] for chunk in indexer.chunks]
    embeddings = embed_texts(contents)
    
    print(f"✓ Created embeddings for {len(indexer.chunks)} RAG chunks")
    return embeddings

if __name__ == "__main__":
    # Test the enhanced indexer
    indexer = RAGIndexer()
    chunks = indexer.index_document("guide_utilisation_opt.txt")
    
    # Test enhanced search
    print("\n=== Test de recherche améliorée ===")
    
    test_questions = [
        "Je n'arrive pas à ajouter un véhicule",
        "Comment facturer un client?",
        "problème connexion"
    ]
    
    for question in test_questions:
        print(f"\nQuestion: {question}")
        results = indexer.search(question)
        for chunk in results:
            print(f"  Fiche: {chunk['fiche_id']} ({chunk['match_type']}, score: {chunk['score']})")
            print(f"  Title: {chunk['title']}")
