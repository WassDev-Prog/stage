# AI Service - Credit Analysis with LangGraph

Service Python utilisant LangGraph et l'API Groq pour l'analyse intelligente des demandes de crédit.

## Technologies

- **LangGraph**: Framework pour créer des workflows d'agents AI
- **LangChain**: Framework pour les applications LLM
- **Groq API**: API pour les modèles Llama (llama-3.1-70b-versatile)
- **FastAPI**: Framework API web haute performance

## Installation

1. Créer un environnement virtuel:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

2. Installer les dépendances:
```bash
pip install -r requirements.txt
```

3. Configurer la clé API Groq dans `.env` (déjà configurée)

## Démarrage

Lancer le service:
```bash
python main.py
```

Le service sera accessible sur `http://localhost:8000`

## API Endpoints

### POST /analyze
Analyse une demande de crédit

**Body:**
```json
{
  "income": 3000,
  "amount": 15000,
  "duration_months": 24,
  "monthly_payment": 658,
  "purpose": "Achat véhicule",
  "credit_history": "Bon historique",
  "employment_status": "CDI depuis 3 ans"
}
```

**Response:**
```json
{
  "recommendation": "ACCEPTER",
  "reasoning": "...",
  "risk_score": 25,
  "confidence_level": "ÉLEVÉ",
  "messages": [...]
}
```

## Workflow LangGraph

Le workflow comporte 3 étapes:

1. **analyze_ratios**: Analyse les ratios financiers (dette/revenu, montant/revenu)
2. **ai_assessment**: Utilise l'IA Groq pour une analyse détaillée et ajuste le score
3. **final_review**: Génère le résumé final

## Intégration avec le backend Java

Le backend Java peut appeler ce service via HTTP:

```java
RestTemplate restTemplate = new RestTemplate();
String url = "http://localhost:8000/analyze";
CreditAnalysisRequest request = new CreditAnalysisRequest(...);
CreditAnalysisResponse response = restTemplate.postForObject(url, request, CreditAnalysisResponse.class);
```
