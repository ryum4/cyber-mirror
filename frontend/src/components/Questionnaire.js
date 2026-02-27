import React, { useState } from 'react';
import './Questionnaire.css';

function Questionnaire({ questions, onSubmit, loading, language }) {
  const [answers, setAnswers] = useState({});
  const [currentPage, setCurrentPage] = useState(0);
  const questionsPerPage = 2;

  const handleAnswer = (questionId, optionScore) => {
    setAnswers({
      ...answers,
      [questionId]: optionScore
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (Object.keys(answers).length === questions.length) {
      onSubmit(answers);
    } else {
      alert(language === 'fr' ? 'Veuillez répondre à toutes les questions' : 'Please answer all questions');
    }
  };

  const paginatedQuestions = questions.slice(
    currentPage * questionsPerPage,
    (currentPage + 1) * questionsPerPage
  );

  const totalPages = Math.ceil(questions.length / questionsPerPage);

  return (
    <div className="questionnaire">
      <h2>{language === 'fr' ? 'Questionnaire de Cybersécurité' : 'Cybersecurity Questionnaire'}</h2>
      <p className="questionnaire-subtitle">
        {language === 'fr' 
          ? 'Répondez à quelques questions sur vos habitudes numériques'
          : 'Answer a few questions about your digital habits'}
      </p>
      
      <form onSubmit={handleSubmit}>
        {paginatedQuestions.map((question) => (
          <div key={question.id} className="question-group">
            <div className="question-header">
              <label className="question-title">{question.title}</label>
              <span className="thematic-badge">{question.thematic}</span>
            </div>
            
            <div className="options-group">
              {question.options && question.options.map((option, idx) => (
                <label key={idx} className="option-label">
                  <input
                    type="radio"
                    name={question.id}
                    value={option.score}
                    checked={answers[question.id] === option.score}
                    onChange={() => handleAnswer(question.id, option.score)}
                    className="option-radio"
                  />
                  <span className="option-text">{option.text}</span>
                  <span className="option-score">({option.score} pts)</span>
                </label>
              ))}
            </div>
          </div>
        ))}

        <div className="pagination">
          <button
            type="button"
            onClick={() => setCurrentPage(Math.max(0, currentPage - 1))}
            disabled={currentPage === 0}
            className="pagination-btn"
          >
            {language === 'fr' ? '← Précédent' : '← Previous'}
          </button>
          <span className="pagination-info">
            {currentPage + 1} / {totalPages}
          </span>
          <button
            type="button"
            onClick={() => setCurrentPage(Math.min(totalPages - 1, currentPage + 1))}
            disabled={currentPage === totalPages - 1}
            className="pagination-btn"
          >
            {language === 'fr' ? 'Suivant →' : 'Next →'}
          </button>
        </div>

        <button 
          type="submit" 
          className="submit-btn"
          disabled={loading || Object.keys(answers).length !== questions.length}
        >
          {loading ? (language === 'fr' ? 'Chargement...' : 'Loading...') : (language === 'fr' ? 'Analyser' : 'Analyze')}
        </button>
      </form>
    </div>
  );
}

export default Questionnaire;
