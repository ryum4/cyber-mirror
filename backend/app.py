"""
Application Flask - Cyber Mirror
API de sensibilisation à la cybersécurité
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, jsonify, request
from flask_cors import CORS
from config import Config
from scoring import scoring_engine
from llm_generator import llm_generator

app = Flask(__name__)
CORS(app)

# Configuration depuis le module config
THEMATIC_WEIGHTS = Config.THEMATIC_WEIGHTS


# ============ Routes de santé ============

@app.route('/api/health', methods=['GET'])
def health():
    """Vérification de l'état du serveur"""
    return jsonify({
        'status': 'ok',
        'message': 'Cyber Mirror API is running'
    })


# ============ Routes du questionnaire ============

@app.route('/api/questionnaire', methods=['GET'])
def get_questionnaire():
    """Retourne le questionnaire complet avec les questions et options"""
    questions = scoring_engine.get_all_questions()
    
    formatted_questions = []
    for q_id in sorted(questions.keys()):
        q_config = questions[q_id]
        formatted_questions.append({
            'id': q_id,
            'title': q_config['title'],
            'thematic': q_config['thematic'],
            'max_score': q_config['max_score'],
            'options': q_config.get('options', [])
        })
    
    return jsonify({
        'questions': formatted_questions,
        'thematic_weights': Config.THEMATIC_WEIGHTS
    })


# ============ Routes de scoring ============

@app.route('/api/score', methods=['POST'])
def calculate_score():
    """Calcule les scores basés sur les réponses du questionnaire"""
    try:
        data = request.get_json()
        answers = data.get('answers', {})
        
        if not answers:
            return jsonify({'error': 'No answers provided'}), 400
        
        # Calcul des scores
        scores_result = scoring_engine.calculate_scores(answers)
        
        return jsonify(scores_result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============ Routes d'IA ============

@app.route('/api/synthesis', methods=['POST'])
def generate_synthesis():
    """Génère une synthèse pédagogique via OpenAI"""
    try:
        data = request.get_json()
        scores_data = data.get('scores', {})
        language = data.get('language', 'fr')
        
        if not scores_data:
            return jsonify({'error': 'No scores provided'}), 400
        
        # Génération de la synthèse
        summary = llm_generator.generate_summary(scores_data, language)
        
        return jsonify({
            'summary': summary,
            'language': language
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/full-report', methods=['POST'])
def get_full_report():
    """Génère un rapport complet: scores + synthèse IA"""
    try:
        data = request.get_json()
        answers = data.get('answers', {})
        language = data.get('language', 'fr')
        
        if not answers:
            return jsonify({'error': 'No answers provided'}), 400
        
        # Calcul des scores
        scores_result = scoring_engine.calculate_scores(answers)
        
        # Génération de la synthèse
        summary = llm_generator.generate_summary(scores_result, language)
        
        return jsonify({
            'scores': scores_result,
            'summary': summary,
            'language': language
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============ Gestion des erreurs ============

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("🔐 Cyber Mirror API Server Starting...")
    print("📡 Backend running on:")
    print("   - http://localhost:5000")
    print("   - http://127.0.0.1:5000")
    print("\n✅ Press Ctrl+C to stop\n")
    
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise 
    