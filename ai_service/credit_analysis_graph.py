from typing import TypedDict, Annotated, Sequence
from operator import add
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
import os
from dotenv import load_dotenv

load_dotenv()

class CreditAnalysisState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add]
    client_data: dict
    risk_score: float
    recommendation: str
    reasoning: str
    confidence: str

def initialize_model():
    """Initialize the Groq LLM"""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables")
    
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        api_key=api_key
    )

llm = initialize_model()

def calculate_risk_score_from_ratio(debt_ratio: float) -> float:
    """
    Calculate risk score based on debt-to-income ratio with fine granularity.
    Uses 10-point increments from 10 to 100.
    
    Args:
        debt_ratio: Debt-to-income ratio as percentage (e.g., 11.78 for 11.78%)
    
    Returns:
        Risk score from 10 to 100 (increments of 10)
    """
    if debt_ratio <= 10:
        return 10 
    elif debt_ratio <= 15:
        return 20  
    elif debt_ratio <= 20:
        return 30  
    elif debt_ratio <= 25:
        return 40 
    elif debt_ratio <= 30:
        return 50 
    elif debt_ratio <= 35:
        return 60 
    elif debt_ratio <= 40:
        return 70 
    elif debt_ratio <= 45:
        return 80  
    elif debt_ratio <= 50:
        return 90
    else:
        return 100

def analyze_financial_ratios(state: CreditAnalysisState) -> CreditAnalysisState:
    """Analyze financial ratios and calculate initial risk score"""
    client_data = state["client_data"]
    
    income = client_data.get("income", 0)
    amount = client_data.get("amount", 0)
    duration = client_data.get("duration_months", 0)
    monthly_payment = client_data.get("monthly_payment", 0)
    
    debt_to_income = (monthly_payment / income * 100) if income > 0 else 100
    
    amount_to_income = (amount / income) if income > 0 else 10
    
    initial_risk = calculate_risk_score_from_ratio(debt_to_income)
    
    state["risk_score"] = initial_risk
    
    analysis_msg = f"""
Analyse financière initiale:
- Ratio dette/revenu: {debt_to_income:.1f}%
- Ratio montant/revenu: {amount_to_income:.1f}x
- Score de risque initial: {initial_risk}/100
"""
    
    state["messages"].append(SystemMessage(content=analysis_msg))
    
    return state

def ai_risk_assessment(state: CreditAnalysisState) -> CreditAnalysisState:
    """Use AI to perform detailed risk assessment"""
    client_data = state["client_data"]
    initial_risk = state["risk_score"]
    
    income = client_data.get('income', 0)
    monthly_payment = client_data.get('monthly_payment', 0)
    debt_ratio = (monthly_payment / income * 100) if income > 0 else 100
    
    risk_score = calculate_risk_score_from_ratio(debt_ratio)
    state["risk_score"] = risk_score
    
    if debt_ratio <= 25:
        state["recommendation"] = "ACCEPTER"
        state["reasoning"] = f"Client en zone VERTE: la mensualité ({monthly_payment}€) représente {debt_ratio:.1f}% du revenu ({income}€). Profil très favorable, risque faible (score {risk_score}/100)."
        state["confidence"] = "ÉLEVÉ"
        state["messages"].append(SystemMessage(content=f"Règle automatique: ACCEPTER (ratio {debt_ratio:.1f}% ≤ 25% - Zone verte)"))
        return state
    elif debt_ratio <= 40:
        state["recommendation"] = "ACCEPTER"
        state["reasoning"] = f"Client en zone JAUNE: la mensualité ({monthly_payment}€) représente {debt_ratio:.1f}% du revenu ({income}€). Profil acceptable avec risque modéré (score {risk_score}/100). Capacité d'emprunt confirmée."
        state["confidence"] = "ÉLEVÉ"
        state["messages"].append(SystemMessage(content=f"Règle automatique: ACCEPTER (ratio {debt_ratio:.1f}% entre 25% et 40% - Zone jaune acceptable)"))
        return state
    elif debt_ratio <= 50:
        state["messages"].append(SystemMessage(content=f"Zone ORANGE (ratio {debt_ratio:.1f}%): Analyse approfondie requise avec IA"))
    else:
        state["risk_score"] = 100
        state["recommendation"] = "REFUSER"
        state["reasoning"] = f"Client en zone ROUGE: la mensualité ({monthly_payment}€) représente {debt_ratio:.1f}% du revenu ({income}€). Risque critique (score 100/100). Capacité d'emprunt insuffisante."
        state["confidence"] = "ÉLEVÉ"
        state["messages"].append(SystemMessage(content=f"Règle automatique: REFUSER (ratio {debt_ratio:.1f}% > 50% - Zone rouge critique)"))
        return state
    
    prompt = f"""
En tant qu'expert en analyse de crédit bancaire avec une approche favorable au client, évaluez la demande de crédit suivante:

DONNÉES DU CLIENT:
- Revenu mensuel: {client_data.get('income', 0)}€
- Montant demandé: {client_data.get('amount', 0)}€
- Durée: {client_data.get('duration_months', 0)} mois
- Mensualité: {client_data.get('monthly_payment', 0)}€
- Ratio dette/revenu: {debt_ratio:.1f}% (ZONE ORANGE - entre 40% et 50% - nécessite analyse approfondie)
- But du crédit: {client_data.get('purpose', 'Non spécifié')}
- Historique de crédit: {client_data.get('credit_history', 'Non spécifié')}
- Situation professionnelle: {client_data.get('employment_status', 'Non spécifié')}

ANALYSE FINANCIÈRE INITIALE:
- Score de risque basé sur les ratios: {risk_score}/100

NOUVELLE POLITIQUE DE TOLÉRANCE AU RISQUE (GRANULARITÉ 10 POINTS):
Barème de scoring par ratio dette/revenu:
- 0-10%: Score 10 (Très faible risque - ACCEPTER)
- 10-15%: Score 20 (Faible risque - ACCEPTER)
- 15-20%: Score 30 (Faible-modéré - ACCEPTER)
- 20-25%: Score 40 (Modéré - ACCEPTER)
- 25-30%: Score 50 (Modéré acceptable - ACCEPTER)
- 30-35%: Score 60 (Modéré-élevé - ANALYSER)
- 35-40%: Score 70 (Modéré-élevé, seuil de tolérance - ANALYSER)
- 40-45%: Score 80 (Élevé - ZONE ORANGE, nécessite analyse)
- 45-50%: Score 90 (Très élevé - ZONE ORANGE, nécessite analyse)
- >50%: Score 100 (Critique - REFUSER)

CLIENT ACTUEL: En ZONE ORANGE avec score {risk_score}/100.

CONTEXTE: Le ratio dette/revenu de {debt_ratio:.1f}% est dans la zone limite haute (40-50%). 
Une analyse détaillée est requise pour évaluer les facteurs qualitatifs positifs.

TÂCHE:
1. Analysez en détail TOUS les facteurs de risque ET les facteurs positifs
2. Évaluez la capacité réelle de remboursement au-delà du simple ratio
3. Considérez les facteurs stabilisants: emploi stable, historique de crédit, but du crédit (investissement productif vs consommation)
4. Donnez une recommandation: "ACCEPTER AVEC RÉSERVES" ou "REFUSER"
5. Fournissez une justification détaillée
6. Indiquez votre niveau de confiance: "ÉLEVÉ", "MODÉRÉ", ou "FAIBLE"

DIRECTIVES:
- Un score 80 en zone ORANGE peut être ACCEPTABLE AVEC RÉSERVES si les facteurs qualitatifs sont positifs
- Un score 90 en zone ORANGE est CRITIQUE - Refusez sauf circonstances exceptionnelles
- Privilégiez l'analyse qualitative plutôt que le ratio seul

Répondez au format JSON suivant:
{{
    "risk_score": <nombre entre 0 et 100>,
    "recommendation": "ACCEPTER" ou "ACCEPTER AVEC RÉSERVES" ou "REFUSER",
    "reasoning": "<justification détaillée>",
    "confidence": "ÉLEVÉ" ou "MODÉRÉ" ou "FAIBLE"
}}
"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    # Parse the response (assuming the model returns JSON)
    try:
        import json
        # Extract JSON from response if needed
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        result = json.loads(content)
        
        state["risk_score"] = result.get("risk_score", risk_score)
        state["recommendation"] = result.get("recommendation", "EN ATTENTE")
        state["reasoning"] = result.get("reasoning", "Analyse non disponible")
        state["confidence"] = result.get("confidence", "MODÉRÉ")
        
    except Exception as e:
        # Fallback to initial assessment if parsing fails
        state["recommendation"] = "ACCEPTER AVEC RÉSERVES" if risk_score < 70 else "REFUSER"
        state["reasoning"] = f"Analyse basée sur les ratios financiers uniquement. Score de risque: {risk_score}/100"
        state["confidence"] = "MODÉRÉ"
    
    state["messages"].append(response)
    
    return state

def final_review(state: CreditAnalysisState) -> CreditAnalysisState:
    """Final review and summary"""
    summary = f"""
RÉSUMÉ DE L'ANALYSE DE CRÉDIT:
================================
Recommandation: {state['recommendation']}
Score de risque final: {state['risk_score']}/100
Niveau de confiance: {state['confidence']}
Justification: {state['reasoning']}
================================
"""
    
    state["messages"].append(SystemMessage(content=summary))
    
    return state

def create_credit_analysis_graph():
    """Create the LangGraph workflow for credit analysis"""
    workflow = StateGraph(CreditAnalysisState)
    
    # Add nodes
    workflow.add_node("analyze_ratios", analyze_financial_ratios)
    workflow.add_node("ai_assessment", ai_risk_assessment)
    workflow.add_node("final_review", final_review)
    
    # Define edges
    workflow.set_entry_point("analyze_ratios")
    workflow.add_edge("analyze_ratios", "ai_assessment")
    workflow.add_edge("ai_assessment", "final_review")
    workflow.add_edge("final_review", END)
    
    return workflow.compile()

# Create the graph
credit_graph = create_credit_analysis_graph()

def analyze_credit_request(client_data: dict) -> dict:
    """
    Analyze a credit request using the LangGraph workflow
    
    Args:
        client_data: Dictionary containing client and credit information
        
    Returns:
        Dictionary with analysis results
    """
    initial_state = {
        "messages": [],
        "client_data": client_data,
        "risk_score": 0,
        "recommendation": "",
        "reasoning": "",
        "confidence": ""
    }
    
    # Run the graph
    result = credit_graph.invoke(initial_state)
    
    return {
        "recommendation": result["recommendation"],
        "reasoning": result["reasoning"],
        "risk_score": result["risk_score"],
        "confidence_level": result["confidence"],
        "messages": [msg.content for msg in result["messages"]]
    }

if __name__ == "__main__":
    # Test the graph
    test_data = {
        "income": 3000,
        "amount": 15000,
        "duration_months": 24,
        "monthly_payment": 658,
        "purpose": "Achat véhicule",
        "credit_history": "Bon historique",
        "employment_status": "CDI depuis 3 ans"
    }
    
    result = analyze_credit_request(test_data)
    print("=== RÉSULTAT DE L'ANALYSE ===")
    print(f"Recommandation: {result['recommendation']}")
    print(f"Score de risque: {result['risk_score']}/100")
    print(f"Confiance: {result['confidence_level']}")
    print(f"Justification: {result['reasoning']}")
