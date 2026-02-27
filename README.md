# Cyber Mirror

Application de sensibilisation à la cybersécurité.

## Démarrage

### Windows
```powershell
cd "C:\Users\paul2\OneDrive\Documents\ProjetS6\cyber-mirror"
.\start.ps1
```

### Manuel

Terminal 1 (Backend):
```
cd backend
python app.py
```

Terminal 2 (Frontend):
```
cd frontend
npm start
```

Accès: http://localhost:3000

## Configuration

Fichier `.env` requis:
```
GROQ_API_KEY=votre-cle-groq
LLM_PROVIDER=groq
GROQ_MODEL=llama-3.3-70b-versatile
```

## Structure

```
backend/
  app.py
  config.py
  scoring.py
  llm_generator.py
  requirements.txt

frontend/
  src/App.js
  src/components/
```

## API

- GET /api/health
- GET /api/questionnaire
- POST /api/score
- POST /api/synthesis
