"""
Générateur de synthèse pédagogique avec support multi-LLM:
1. Groq: API gratuite et rapide (https://groq.com)
2. OpenAI: API cloud commerciale
3. Ollama: Modèle local (mistral, llama3, etc.)
"""

import os
import requests
from pathlib import Path
from dotenv import load_dotenv

# Charger les variables d'environnement du .env (chercher jusqu'au répertoire parent)
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)


class LLMGenerator:
    """Génère des synthèses pédagogiques via Groq, OpenAI ou Ollama"""
    
    def __init__(self):
        self.provider = os.getenv('LLM_PROVIDER', 'groq').lower()
        
        if self.provider == 'groq':
            self._init_groq()
        elif self.provider == 'openai':
            self._init_openai()
        elif self.provider == 'ollama':
            self._init_ollama()
        else:
            raise ValueError(f"Provider LLM non reconnu: {self.provider}")
    
    def _init_groq(self):
        """Initialisation du provider Groq"""
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        self.model = os.getenv('GROQ_MODEL', 'mixtral-8x7b-32768')
        
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY non défini dans .env")
        
        try:
            import openai
            # Configurer OpenAI pour utiliser l'API Groq
            openai.api_key = self.groq_api_key
            openai.api_base = "https://api.groq.com/openai/v1"
            print(f"✨ Groq activé (modèle: {self.model})")
        except ImportError:
            raise ImportError("OpenAI library not installed. Install with: pip install openai")
    
    def _init_openai(self):
        """Initialisation du provider OpenAI"""
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.model = "gpt-3.5-turbo"
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY non défini dans .env")
        
        try:
            import openai
            openai.api_key = self.api_key
            print(f"🤖 OpenAI activé (modèle: {self.model})")
        except ImportError:
            raise ImportError("OpenAI library not installed. Install with: pip install openai")
    
    def _init_ollama(self):
        """Initialisation du provider Ollama"""
        self.ollama_url = os.getenv('OLLAMA_URL', 'http://localhost:11434')
        self.model = os.getenv('OLLAMA_MODEL', 'mistral')
        print(f"🐘 Ollama activé: {self.ollama_url} (modèle: {self.model})")
    
    def generate_summary(self, scores_data, language='fr'):
        """
        Génère une synthèse pédagogique basée sur les scores
        
        Args:
            scores_data: dict avec 'thematic_scores', 'global_score', 'risk_level'
            language: langue de la synthèse ('fr' ou 'en')
            
        Returns:
            str: synthèse pédagogique générée
        """
        system_prompt = self._get_system_prompt(language)
        user_prompt = self._build_prompt(scores_data, language)
        
        try:
            if self.provider == 'ollama':
                return self._generate_with_ollama(system_prompt, user_prompt)
            else:  # groq ou openai
                return self._generate_with_openai_compatible(system_prompt, user_prompt)
        except Exception as e:
            error_msg = f"Erreur lors de la génération: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg
    
    def _generate_with_openai_compatible(self, system_prompt, user_prompt):
        """Génération via API compatible OpenAI (Groq ou OpenAI)"""
        import openai
        
        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        return response['choices'][0]['message']['content'].strip()
    
    def _generate_with_ollama(self, system_prompt, user_prompt):
        """Génération via Ollama (local)"""
        url = f"{self.ollama_url}/api/chat"
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False,
            "temperature": 0.7,
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if 'message' in result and 'content' in result['message']:
                return result['message']['content'].strip()
            else:
                raise ValueError(f"Format de réponse inattendu: {result}")
        
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Impossible de se connecter à Ollama sur {self.ollama_url}. "
                f"Assurez-vous que Ollama est lancé avec: docker-compose up ollama"
            )
        except Exception as e:
            raise Exception(f"Erreur Ollama: {str(e)}")
    
    def _get_system_prompt(self, language='fr'):
        """Prompt système strict pour éviter les hallucinations"""
        if language == 'fr':
            return """Tu es un expert en cybersécurité agissant comme coach de sensibilisation.

CONTRAINTES STRICTES:
1. Tu DOIS baser TOUS tes conseils sur les scores fournis
2. Tu n'INVENTES JAMAIS de chiffres ou de données
3. Tu ne dois mentionner QUE les faiblesses identifiées par les scores
4. Tu fournis des conseils pratiques et accessibles
5. Tu utilises un ton bienveillant et encourageant

FORMAT DE RÉPONSE DEMANDÉ:
- Analyse brève des points faibles identifiés par les scores
- Conseils pratiques et prioritaires pour chaque point faible
- Message encourageant approprié au niveau de risque détecté"""
        else:
            return """You are a cybersecurity expert acting as an awareness coach.

STRICT CONSTRAINTS:
1. You MUST base ALL your advice on the provided scores
2. You NEVER invent numbers or data
3. Only mention weaknesses identified by the scores
4. Provide practical and accessible advice
5. Use a kind and encouraging tone

RESPONSE FORMAT:
- Brief analysis of weaknesses identified by scores
- Practical and prioritized advice for each weakness
- Encouraging message appropriate to the detected risk level"""
    
    def _build_prompt(self, scores_data, language='fr'):
        """Construit le prompt utilisateur avec les données de scoring"""
        thematic_scores = scores_data['thematic_scores']
        global_score = scores_data['global_score']
        risk_level = scores_data['risk_level']
        
        risk_level_text = {
            'low': {'fr': 'Faible', 'en': 'Low'},
            'moderate': {'fr': 'Modéré', 'en': 'Moderate'},
            'high': {'fr': 'Élevé', 'en': 'High'}
        }[risk_level].get(language, risk_level)
        
        thematic_names = {
            'passwords': {'fr': 'Mots de passe', 'en': 'Passwords'},
            'web_browsing': {'fr': 'Navigation web', 'en': 'Web Browsing'},
            'emails': {'fr': 'Emails/Phishing', 'en': 'Emails/Phishing'},
            'social_media': {'fr': 'Réseaux sociaux', 'en': 'Social Media'}
        }
        
        scores_text = "\n".join([
            f"- {thematic_names.get(k, {}).get(language, k)}: {v:.1f}/10"
            for k, v in thematic_scores.items()
        ])
        
        if language == 'fr':
            return f"""Basé sur ce profil de cybersécurité, génère une synthèse pédagogique:

Score global de risque: {global_score:.1f}/100
Niveau de risque: {risk_level_text}

Scores par thématique:
{scores_text}

Génère une synthèse qui:
1. Analyse les points faibles identifiés
2. Propose des actions pratiques
3. Encourage l'utilisateur"""
        else:
            return f"""Based on this cybersecurity profile, generate an educational summary:

Overall risk score: {global_score:.1f}/100
Risk level: {risk_level_text}

Thematic scores:
{scores_text}

Generate a summary that:
1. Analyzes identified weaknesses
2. Proposes practical actions
3. Encourages the user"""
    
    def set_model(self, model_name):
        """Change le modèle utilisé"""
        self.model = model_name


# Instance globale
llm_generator = LLMGenerator()
