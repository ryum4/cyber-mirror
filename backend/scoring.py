"""
Système de scoring déterministe pour Cyber Mirror
Calcul transparent et reproductible des scores de risque
"""

from config import Config


class ScoringEngine:
    """Moteur de calcul des scores de cybersécurité"""
    
    def __init__(self):
        self.weights = Config.THEMATIC_WEIGHTS
        self.risk_levels = Config.RISK_LEVELS
        
        # Définition complète des questions avec options et points
        self.questions_config = {
            'q1': {
                'thematic': 'passwords',
                'title': 'Type de mot de passe utilisé',
                'max_score': 10,
                'options': [
                    {'text': 'Mot de passe unique et complexe', 'score': 0},
                    {'text': 'Variations du même mot de passe', 'score': 5},
                    {'text': 'Mot de passe simple', 'score': 10},
                    {'text': 'Ne sait pas', 'score': 8}
                ]
            },
            'q2': {
                'thematic': 'passwords',
                'title': 'Gestion des mots de passe',
                'max_score': 10,
                'options': [
                    {'text': 'Gestionnaire de mots de passe', 'score': 0},
                    {'text': 'Mémorisation personnelle', 'score': 4},
                    {'text': 'Notes non sécurisées', 'score': 10},
                    {'text': 'Navigateur', 'score': 6}
                ]
            },
            'q3': {
                'thematic': 'passwords',
                'title': 'Authentification à deux facteurs',
                'max_score': 10,
                'options': [
                    {'text': 'Toujours', 'score': 0},
                    {'text': 'Parfois', 'score': 4},
                    {'text': 'Rarement', 'score': 7},
                    {'text': 'Jamais', 'score': 10}
                ]
            },
            'q4': {
                'thematic': 'web_browsing',
                'title': 'Vérification HTTPS des sites visités',
                'max_score': 10,
                'options': [
                    {'text': 'Toujours', 'score': 0},
                    {'text': 'Souvent', 'score': 3},
                    {'text': 'Rarement', 'score': 7},
                    {'text': 'Jamais', 'score': 10}
                ]
            },
            'q5': {
                'thematic': 'web_browsing',
                'title': 'Gestion des plugins et extensions de navigateur',
                'max_score': 10,
                'options': [
                    {'text': 'Vérification avant installation', 'score': 0},
                    {'text': 'Installation occasionnelle', 'score': 5},
                    {'text': 'Installation fréquente sans vérification', 'score': 10},
                    {'text': 'Ne sait pas', 'score': 7}
                ]
            },
            'q6': {
                'thematic': 'web_browsing',
                'title': 'Gestion des cookies',
                'max_score': 8,
                'options': [
                    {'text': 'Personnalisation complète des cookies', 'score': 0},
                    {'text': 'Accepter uniquement les cookies nécessaires', 'score': 2},
                    {'text': 'Tout accepter', 'score': 7},
                    {'text': 'Ne sait pas', 'score': 8}
                ]
            },
            'q7': {
                'thematic': 'emails',
                'title': 'Réaction à un email urgent demandant de cliquer',
                'max_score': 10,
                'options': [
                    {'text': 'Vérification avant d\'agir', 'score': 0},
                    {'text': 'Cliquer sur le lien', 'score': 8},
                    {'text': 'Répondre au mail', 'score': 10},
                    {'text': 'Ignorer', 'score': 3}
                ]
            },
            'q8': {
                'thematic': 'emails',
                'title': 'Vérification de l\'adresse email de l\'expéditeur',
                'max_score': 10,
                'options': [
                    {'text': 'Toujours', 'score': 0},
                    {'text': 'Parfois', 'score': 4},
                    {'text': 'Rarement', 'score': 7},
                    {'text': 'Jamais', 'score': 10}
                ]
            },
            'q9': {
                'thematic': 'emails',
                'title': 'Reconnaissance des emails de phishing',
                'max_score': 8,
                'options': [
                    {'text': 'Oui, facilement', 'score': 0},
                    {'text': 'Oui, mais pas toujours', 'score': 4},
                    {'text': 'Non', 'score': 8},
                    {'text': 'Incertain', 'score': 6}
                ]
            },
            'q10': {
                'thematic': 'social_media',
                'title': 'Partage d\'informations personnelles sur les réseaux sociaux',
                'max_score': 10,
                'options': [
                    {'text': 'Rarement', 'score': 0},
                    {'text': 'Parfois', 'score': 3},
                    {'text': 'Souvent', 'score': 7},
                    {'text': 'Ne fait pas attention', 'score': 10}
                ]
            }
        }
    
    def calculate_scores(self, answers):
        """
        Calcule les scores de risque pour chaque thématique
        
        Args:
            answers: dict avec clés q1, q2, ... et valeurs de réponse (0-max_score)
            
        Returns:
            dict avec scores par thématique et score global
        """
        thematic_scores = {thematic: [] for thematic in self.weights.keys()}
        
        # Calcul des scores par question
        for question_id, answer_value in answers.items():
            if question_id not in self.questions_config:
                continue
                
            config = self.questions_config[question_id]
            thematic = config['thematic']
            max_score = config['max_score']
            
            # Normaliser la réponse (0-10)
            normalized_score = self._normalize_score(answer_value, max_score)
            thematic_scores[thematic].append(normalized_score)
        
        # Calcul des moyennes par thématique
        thematic_averages = {}
        for thematic, scores in thematic_scores.items():
            if scores:
                thematic_averages[thematic] = sum(scores) / len(scores)
            else:
                thematic_averages[thematic] = 0
        
        # Calcul du score global pondéré
        global_score = sum(
            thematic_averages[thematic] * weight
            for thematic, weight in self.weights.items()
        )
        
        # Conversion en échelle 0-100 (cohérent avec l'affichage frontend)
        global_score = global_score * 10
        
        return {
            'thematic_scores': thematic_averages,
            'global_score': global_score,
            'risk_level': self._get_risk_level(global_score)
        }
    
    def _normalize_score(self, value, max_value):
        """Normalise un score à une échelle 0-10"""
        if max_value == 0:
            return 0
        return (value / max_value) * 10
    
    def _get_risk_level(self, score):
        """Détermine le niveau de risque (low, moderate, high)"""
        for level, (min_val, max_val) in self.risk_levels.items():
            if min_val <= score < max_val:
                return level
        return 'high'
    
    def get_question_details(self, question_id):
        """Retourne les détails d'une question"""
        if question_id in self.questions_config:
            return self.questions_config[question_id]
        return None
    
    def get_all_questions(self):
        """Retourne toutes les questions avec leurs configurations et options"""
        return self.questions_config


# Instance globale
scoring_engine = ScoringEngine()
