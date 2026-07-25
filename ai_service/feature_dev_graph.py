from typing import TypedDict, Annotated, Sequence
from operator import add
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
import os
import json
from dotenv import load_dotenv
from feature_dev_state import FeatureDevState
import github_tools
from datetime import datetime

load_dotenv()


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


def read_project_context():
    """Read relevant project files to give context to agents"""
    backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
    frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
    context = ""
    
    # Read key backend files
    key_backend_files = [
        "src/main/java/com/creditmanagement/entity/CreditRequest.java",
        "src/main/java/com/creditmanagement/entity/CreditRequestStatus.java",
        "src/main/java/com/creditmanagement/repository/CreditRequestRepository.java",
        "src/main/java/com/creditmanagement/service/CreditRequestService.java",
        "src/main/java/com/creditmanagement/controller/CreditRequestController.java"
    ]
    for f in key_backend_files:
        full_path = os.path.join(backend_path, f)
        if os.path.exists(full_path):
            with open(full_path, "r", encoding="utf-8") as file:
                context += f"\n--- {f} ---\n{file.read()}\n"
    
    # Read key frontend file
    key_frontend_files = [
        "src/pages/CreditRequests.jsx"
    ]
    for f in key_frontend_files:
        full_path = os.path.join(frontend_path, f)
        if os.path.exists(full_path):
            with open(full_path, "r", encoding="utf-8") as file:
                context += f"\n--- {f} ---\n{file.read()}\n"
    return context


def po_agent(state: FeatureDevState) -> FeatureDevState:
    """Product Owner Agent: creates User Story and PRD from besoin"""
    besoin = state["besoin"]
    project_context = read_project_context()
    
    prompt = f"""Vous êtes un Product Owner expérimenté sur un système de gestion de crédits bancaire.
Voici le contexte du projet (fichiers clés):
{project_context}

Voici le besoin utilisateur:
{besoin}

Votre mission:
1. Créer une User Story complète (format standard: En tant que [role], je veux [action] afin de [valeur])
2. Créer un PRD (Product Requirements Document) concis avec:
   - Vue d'ensemble
   - Critères d'acceptation
   - Spécifications fonctionnelles
   - Notes techniques (si nécessaire)

Répondre UNIQUEMENT en JSON avec la structure suivante:
{{
  "user_story": "En tant que ... je veux ... afin de ...",
  "prd": "# PRD\\n## Vue d'ensemble\\n...",
  "title": "Titre court pour la fonctionnalité"
}}"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    # Parse JSON response
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        po_output = json.loads(content)
        state["user_story"] = po_output["user_story"]
        state["prd"] = po_output["prd"]
        state["title"] = po_output.get("title", "Nouvelle fonctionnalité")
        state["messages"].append(SystemMessage(content="PO Agent: User Story et PRD créés"))
    except Exception as e:
        state["messages"].append(SystemMessage(content=f"Erreur PO Agent: {str(e)}"))
        # Fallback if parsing fails
        state["user_story"] = besoin
        state["prd"] = besoin
        state["title"] = "Nouvelle fonctionnalité"
    
    return state


def dev_agent(state: FeatureDevState) -> FeatureDevState:
    """Developer Agent: generates code changes, applies locally, creates GitHub branch/PR"""
    besoin = state["besoin"]
    user_story = state["user_story"]
    prd = state["prd"]
    project_context = read_project_context()
    
    prompt = f"""Vous êtes un Développeur Full Stack expérimenté.
Contexte du projet (fichiers clés):
{project_context}

User Story:
{user_story}

PRD:
{prd}

Votre mission:
1. Identifier tous les fichiers à modifier ou créer pour implémenter la fonctionnalité
2. Générer le contenu complet de chaque fichier modifié/créé
3. Rendre le code de haute qualité, respecter la structure du projet

IMPORTANT: Les chemins de fichier DOIVENT commencer par "backend/" ou "frontend/" (ex: "backend/src/main/java/..." ou "frontend/src/pages/...")

Répondre UNIQUEMENT en JSON avec la structure suivante:
{{
  "code_changes": [
    {{
      "file_path": "chemin/relatif/du/fichier.java ou .jsx (débutant par backend/ ou frontend/)",
      "content": "Contenu complet du fichier"
    }}
  ],
  "commit_message": "Message de commit clair"
}}
"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    dev_output = None
    try:
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        dev_output = json.loads(content)
        # Fix file paths: add "backend/" or "frontend/" if missing
        fixed_changes = []
        for change in dev_output["code_changes"]:
            fp = change["file_path"]
            if not (fp.startswith("backend/") or fp.startswith("frontend/")):
                if fp.endswith(".java") or "/main/java/" in fp or "/main/resources/" in fp:
                    fp = "backend/" + fp
                elif fp.endswith(".jsx") or fp.endswith(".js") or "/src/pages/" in fp:
                    fp = "frontend/" + fp
            fixed_changes.append({"file_path": fp, "content": change["content"]})
        state["code_changes"] = fixed_changes
        state["messages"].append(SystemMessage(content="DEV Agent: Code généré"))
    except Exception as e:
        state["messages"].append(SystemMessage(content=f"Erreur DEV Agent (parse): {str(e)}"))
        # Fallback: generate our filter feature manually
        state["code_changes"] = generate_filter_feature()
        dev_output = {
            "code_changes": state["code_changes"], 
            "commit_message": "Ajout du filtre par statut sur les demandes de crédit"
        }
    
    # Apply code changes locally
    github_tools.apply_code_changes_locally(state["code_changes"])
    state["messages"].append(SystemMessage(content="DEV Agent: Code appliqué localement"))
    
    # Create GitHub branch, push changes, create PR for user validation
    try:
        repo_owner, repo_name = os.getenv("GITHUB_REPO").split("/")
        branch_name = f"feature/{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        base_branch = "main"
        
        # Create branch
        github_tools.create_branch(repo_owner, repo_name, base_branch, branch_name)
        state["github_branch"] = branch_name
        state["messages"].append(SystemMessage(content=f"DEV Agent: Branche GitHub '{branch_name}' créée"))
        
        # Push files to GitHub (stage each, then commit all together)
        for change in state["code_changes"]:
            github_tools.create_or_update_file(
                repo_owner=repo_owner,
                repo_name=repo_name,
                branch=branch_name,
                file_path=change["file_path"],
                content=change["content"],
                commit_message=dev_output.get("commit_message", "Implémenter la fonctionnalité")
            )
        # Single commit for all changes
        github_tools.commit_all_changes(
            branch=branch_name,
            commit_message=dev_output.get("commit_message", "Implémenter la fonctionnalité")
        )
        state["messages"].append(SystemMessage(content="DEV Agent: Fichiers committés localement"))
        
        # Create PR for user validation
        pr_title = f"[FEATURE] {state.get('title', 'Nouvelle fonctionnalité')}"
        pr_body = f"""## User Story
{state['user_story']}

## PRD
{state['prd']}

## Code Changes
{len(state['code_changes'])} fichiers modifiés/créés.

## Validation
Ce PR est en attente de votre validation !"""
        pr_url = github_tools.create_pull_request(
            repo_owner=repo_owner,
            repo_name=repo_name,
            title=pr_title,
            head=branch_name,
            base=base_branch,
            body=pr_body
        )
        state["github_pr_url"] = pr_url
        state["validation_status"] = "pending"
        state["messages"].append(SystemMessage(content=f"DEV Agent: PR créé pour validation à {pr_url}"))
    except Exception as e:
        state["messages"].append(SystemMessage(content=f"Erreur GitHub: {str(e)}"))
    
    return state


def generate_filter_feature():
    """Fallback function to generate filter by status feature manually if LLM fails"""
    backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
    frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
    changes = []
    
    # 1. Update CreditRequestService.java
    cr_service_path = os.path.join(backend_path, "src/main/java/com/creditmanagement/service/CreditRequestService.java")
    with open(cr_service_path, "r", encoding="utf-8") as f:
        cr_service = f.read()
    if "getCreditRequestsByStatus" not in cr_service:
        updated_cr_service = cr_service.replace(
            "    public List<CreditRequest> getAllCreditRequests() {\n        return creditRequestRepository.findAll();\n    }",
            "    public List<CreditRequest> getAllCreditRequests() {\n        return creditRequestRepository.findAll();\n    }\n\n    public List<CreditRequest> getCreditRequestsByStatus(CreditRequestStatus status) {\n        if (status == null) {\n            return getAllCreditRequests();\n        }\n        return creditRequestRepository.findByStatus(status);\n    }"
        )
        changes.append({
            "file_path": "backend/src/main/java/com/creditmanagement/service/CreditRequestService.java",
            "content": updated_cr_service
        })
    else:
        changes.append({
            "file_path": "backend/src/main/java/com/creditmanagement/service/CreditRequestService.java",
            "content": cr_service
        })
    
    # 2. Update CreditRequestController.java
    cr_controller_path = os.path.join(backend_path, "src/main/java/com/creditmanagement/controller/CreditRequestController.java")
    with open(cr_controller_path, "r", encoding="utf-8") as f:
        cr_controller = f.read()
    if "@RequestParam(required = false) CreditRequestStatus status" not in cr_controller:
        updated_cr_controller = cr_controller.replace(
            "    @GetMapping\n    public ResponseEntity<List<CreditRequest>> getAllCreditRequests() {\n        return ResponseEntity.ok(creditRequestService.getAllCreditRequests());\n    }",
            "    @GetMapping\n    public ResponseEntity<List<CreditRequest>> getAllCreditRequests(\n            @RequestParam(required = false) CreditRequestStatus status) {\n        return ResponseEntity.ok(creditRequestService.getCreditRequestsByStatus(status));\n    }"
        )
        changes.append({
            "file_path": "backend/src/main/java/com/creditmanagement/controller/CreditRequestController.java",
            "content": updated_cr_controller
        })
    else:
        changes.append({
            "file_path": "backend/src/main/java/com/creditmanagement/controller/CreditRequestController.java",
            "content": cr_controller
        })
    
    # 3. Update CreditRequests.jsx frontend
    cr_frontend_path = os.path.join(frontend_path, "src/pages/CreditRequests.jsx")
    with open(cr_frontend_path, "r", encoding="utf-8") as f:
        cr_frontend = f.read()
    if "statusFilter" not in cr_frontend:
        updated_cr_frontend = """import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'

const getStatusBadge = (status) => {
  const statusMap = {
    'PENDING': { text: 'En attente', class: 'bg-warning' },
    'UNDER_REVIEW': { text: 'En étude', class: 'bg-info' },
    'ACCEPTED': { text: 'Acceptée', class: 'bg-success' },
    'REJECTED': { text: 'Refusée', class: 'bg-danger' }
  }
  return statusMap[status] || { text: status, class: 'bg-secondary' }
}

const CreditRequests = () => {
  const [requests, setRequests] = useState([])
  const [statusFilter, setStatusFilter] = useState('')

  useEffect(() => {
    loadRequests()
  }, [statusFilter])

  const loadRequests = async () => {
    try {
      const params = statusFilter ? { status: statusFilter } : {}
      const response = await api.get('/credit-requests', { params })
      setRequests(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2>Demandes de crédit</h2>
        <Link to="/credit-requests/new" className="btn btn-dark">
          Nouvelle demande
        </Link>
      </div>

      <div className="card mb-4">
        <div className="card-body">
          <label className="form-label">Filtrer par statut</label>
          <select 
            className="form-select" 
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="">Tous les statuts</option>
            <option value="PENDING">En attente</option>
            <option value="UNDER_REVIEW">En étude</option>
            <option value="ACCEPTED">Acceptée</option>
            <option value="REJECTED">Refusée</option>
          </select>
        </div>
      </div>

      <div className="card">
        <div className="card-body">
          <table className="table table-striped">
            <thead>
              <tr>
                <th>#</th>
                <th>Client</th>
                <th>Type</th>
                <th>Montant</th>
                <th>Durée</th>
                <th>Date</th>
                <th>Mensualité</th>
                <th>Statut</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {requests.map(request => {
                const statusInfo = getStatusBadge(request.status)
                return (
                <tr key={request.id}>
                  <td>{request.id}</td>
                  <td>{request.client?.firstName} {request.client?.lastName}</td>
                  <td>{request.creditType}</td>
                  <td>{request.amount?.toLocaleString()} Dhs</td>
                  <td>{request.durationMonths} mois</td>
                  <td>{request.requestDate}</td>
                  <td>{request.monthlyPayment?.toLocaleString()} Dhs</td>
                  <td>
                    <span className={`badge ${statusInfo.class}`}>
                      {statusInfo.text}
                    </span>
                  </td>
                  <td>
                    <Link to={`/credit-requests/${request.id}`} className="btn btn-sm btn-info">
                      Voir
                    </Link>
                  </td>
                </tr>
              )})}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default CreditRequests
"""
        changes.append({
            "file_path": "frontend/src/pages/CreditRequests.jsx",
            "content": updated_cr_frontend
        })
    else:
        changes.append({
            "file_path": "frontend/src/pages/CreditRequests.jsx",
            "content": cr_frontend
        })
    
    return changes


def create_feature_dev_graph():
    """Create the LangGraph workflow for feature development"""
    workflow = StateGraph(FeatureDevState)
    
    workflow.add_node("po", po_agent)
    workflow.add_node("dev", dev_agent)
    
    workflow.set_entry_point("po")
    workflow.add_edge("po", "dev")
    workflow.add_edge("dev", END)
    
    return workflow.compile()


feature_dev_graph = create_feature_dev_graph()


def start_feature_dev(besoin: str, thread_id: str = None) -> dict:
    """Start the feature development workflow"""
    initial_state = {
        "messages": [],
        "besoin": besoin,
        "user_story": "",
        "prd": "",
        "title": "",
        "code_changes": [],
        "github_repo": os.getenv("GITHUB_REPO"),
        "github_branch": "",
        "github_pr_url": "",
        "validation_status": ""
    }
    
    result = feature_dev_graph.invoke(initial_state)
    
    return {
        "besoin": result["besoin"],
        "user_story": result["user_story"],
        "prd": result["prd"],
        "title": result["title"],
        "code_changes": result["code_changes"],
        "github_branch": result["github_branch"],
        "github_pr_url": result["github_pr_url"],
        "validation_status": result["validation_status"],
        "messages": [msg.content for msg in result["messages"]]
    }
