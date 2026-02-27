import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Questionnaire from './components/Questionnaire';
import ResultsRadar from './components/ResultsRadar';
import Summary from './components/Summary';
import './App.css';

const API_BASE = 'http://localhost:5000/api';

function App() {
  const [currentStep, setCurrentStep] = useState('questionnaire'); // questionnaire, results
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [language, setLanguage] = useState('fr');

  // Charger le questionnaire
  useEffect(() => {
    const loadQuestionnaire = async () => {
      try {
        const response = await axios.get(`${API_BASE}/questionnaire`);
        setQuestions(response.data.questions);
      } catch (error) {
        console.error('Erreur lors du chargement du questionnaire:', error);
      }
    };
    loadQuestionnaire();
  }, []);

  // Soumettre les réponses
  const handleSubmit = async (userAnswers) => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/full-report`, {
        answers: userAnswers,
        language: language
      });
      
      setResults(response.data);
      setAnswers(userAnswers);
      setCurrentStep('results');
    } catch (error) {
      console.error('Erreur lors du calcul des scores:', error);
      alert('Erreur lors de l\'envoi du questionnaire');
    } finally {
      setLoading(false);
    }
  };

  // Réinitialiser
  const handleReset = () => {
    setCurrentStep('questionnaire');
    setAnswers({});
    setResults(null);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🔐 Cyber Mirror</h1>
        <p>Analysez vos habitudes numériques avec l'IA</p>
        <div className="language-selector">
          <button 
            onClick={() => setLanguage('fr')} 
            className={language === 'fr' ? 'active' : ''}
          >
            FR
          </button>
          <button 
            onClick={() => setLanguage('en')} 
            className={language === 'en' ? 'active' : ''}
          >
            EN
          </button>
        </div>
      </header>

      <main className="app-main">
        {currentStep === 'questionnaire' && (
          <Questionnaire 
            questions={questions}
            onSubmit={handleSubmit}
            loading={loading}
            language={language}
          />
        )}

        {currentStep === 'results' && results && (
          <div className="results-container">
            <ResultsRadar scores={results.scores} />
            <Summary 
              summary={results.summary}
              scores={results.scores}
              onReset={handleReset}
            />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
