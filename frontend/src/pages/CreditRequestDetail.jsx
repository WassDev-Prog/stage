import { useState, useEffect, useContext, useRef } from 'react'
import { useParams, Link } from 'react-router-dom'
import { AuthContext } from '../context/AuthContext'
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

const CreditRequestDetail = () => {
  const { id } = useParams()
  const [request, setRequest] = useState(null)
  const [documents, setDocuments] = useState([])
  const [comment, setComment] = useState('')
  const [selectedFile, setSelectedFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [creditAnalysis, setCreditAnalysis] = useState(null)
  const [analyzing, setAnalyzing] = useState(false)
  const fileInputRef = useRef(null)
  const { user } = useContext(AuthContext)

  useEffect(() => {
    loadRequest()
    loadDocuments()
  }, [id])

  const loadRequest = async () => {
    try {
      const response = await api.get(`/credit-requests/${id}`)
      setRequest(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const loadDocuments = async () => {
    try {
      const response = await api.get(`/documents/credit-request/${id}`)
      setDocuments(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const handleAnalyze = async () => {
    try {
      setAnalyzing(true)
      const response = await api.get(`/credit-requests/${id}/analyze`)
      setCreditAnalysis(response.data)
    } catch (error) {
      console.error('Erreur:', error)
      alert('Erreur lors de l\'analyse')
    } finally {
      setAnalyzing(false)
    }
  }

  const getRecommendationBadge = (recommendation) => {
    if (recommendation.includes('ACCEPTER')) {
      return { text: recommendation, class: 'bg-success' }
    } else if (recommendation.includes('REFUSER')) {
      return { text: recommendation, class: 'bg-danger' }
    }
    return { text: recommendation, class: 'bg-warning' }
  }

  const getRiskScoreColor = (score) => {
    if (score < 30) return 'text-success'
    if (score < 60) return 'text-warning'
    return 'text-danger'
  }

  const handleStatusChange = async (status) => {
    try {
      await api.put(`/credit-requests/${id}/status?status=${status}&comment=${encodeURIComponent(comment)}`)
      loadRequest()
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const handleDownloadPdf = async () => {
    try {
      console.log('Téléchargement du PDF en cours...')
      console.log('ID de la demande:', id)
      
      const token = localStorage.getItem('token')
      const response = await fetch(`http://localhost:8081/api/credit-requests/${id}/download-pdf`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      
      console.log('Status de la réponse:', response.status)
      
      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`)
      }
      
      const blob = await response.blob()
      console.log('Blob reçu:', blob)
      
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `decision-credit-${id}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
      
      console.log('Téléchargement terminé avec succès')
    } catch (error) {
      console.error('Erreur lors du téléchargement du PDF:', error)
      alert('Erreur lors du téléchargement du PDF: ' + error.message)
    }
  }

  const handleFileSelect = (e) => {
    setSelectedFile(e.target.files[0] || null)
  }

  const handleAddDocument = async () => {
    if (!selectedFile) return

    const formData = new FormData()
    formData.append('file', selectedFile)

    try {
      setUploading(true)
      await api.post(`/documents/upload/${id}`, formData)
      setSelectedFile(null)
      if (fileInputRef.current) fileInputRef.current.value = ''
      loadDocuments()
    } catch (error) {
      console.error('Erreur:', error)
      alert('Erreur lors de l\'ajout du document')
    } finally {
      setUploading(false)
    }
  }

  const handleDeleteDocument = async (documentId) => {
    if (!window.confirm('Voulez-vous supprimer ce document ?')) return

    try {
      await api.delete(`/documents/${documentId}`)
      loadDocuments()
    } catch (error) {
      console.error('Erreur:', error)
      alert('Erreur lors de la suppression du document')
    }
  }

  if (!request) return <div>Chargement...</div>

  const statusInfo = getStatusBadge(request.status)
  const isManager = user.role === 'CREDIT_MANAGER' || user.role === 'ADMIN'
  const canDownloadPdf = user.role === 'CREDIT_MANAGER'
  const isDecided = request.status === 'ACCEPTED' || request.status === 'REJECTED'

  return (
    <div>
      <Link to="/credit-requests" className="btn btn-secondary mb-3">
        ← Retour
      </Link>

      <div className="card mb-4">
        <div className="card-header d-flex justify-content-between align-items-center">
          <h4>Demande #{request.id}</h4>
          <div className="d-flex gap-2">
            <span className={`badge ${statusInfo.class} fs-6`}>
              {statusInfo.text}
            </span>
            {isManager && !isDecided && (
              <button 
                className="btn btn-info" 
                onClick={handleAnalyze}
                disabled={analyzing}
              >
                {analyzing ? 'Analyse...' : 'Analyser IA'}
              </button>
            )}
            {isDecided && canDownloadPdf && (
              <button className="btn btn-primary" onClick={handleDownloadPdf}>
                Télécharger PDF
              </button>
            )}
          </div>
        </div>
        <div className="card-body">
          <h5>Informations du client</h5>
          <div className="row mb-4">
            <div className="col-md-6">
              <p><strong>Nom:</strong> {request.client?.firstName} {request.client?.lastName}</p>
              <p><strong>Email:</strong> {request.client?.email}</p>
              <p><strong>Téléphone:</strong> {request.client?.phone}</p>
            </div>
            <div className="col-md-6">
              <p><strong>Adresse:</strong> {request.client?.address}</p>
              <p><strong>Salaire:</strong> {request.client?.income?.toLocaleString()} Dhs</p>
            </div>
          </div>

          <h5>Informations financières</h5>
          <div className="row mb-4">
            <div className="col-md-6">
              <p><strong>Type de crédit:</strong> {request.creditType}</p>
              <p><strong>Montant:</strong> {request.amount?.toLocaleString()} Dhs</p>
              <p><strong>Durée:</strong> {request.durationMonths} mois</p>
            </div>
            <div className="col-md-6">
              <p><strong>Mensualité:</strong> {request.monthlyPayment?.toLocaleString()} Dhs</p>
              <p><strong>Date de demande:</strong> {request.requestDate}</p>
            </div>
          </div>

          {isDecided && request.decisionMaker && (
            <div className="alert alert-light border mb-4">
              <h6>Information de la décision</h6>
              <p className="mb-1">
                <strong>Décidé par:</strong> {request.decisionMaker.firstName}
              </p>
              <p className="mb-0">
                <strong>Date de décision:</strong> {request.decisionDate}
              </p>
            </div>
          )}

          {creditAnalysis && (
            <div className="alert alert-light border mb-4">
              <h6 className="mb-3">
                <i className="bi bi-robot"></i> Analyse IA
              </h6>
              <div className="mb-3">
                <span className={`badge ${getRecommendationBadge(creditAnalysis.recommendation).class} fs-6`}>
                  {getRecommendationBadge(creditAnalysis.recommendation).text}
                </span>
              </div>
              <div className="mb-3">
                <strong>Score de risque:</strong> 
                <span className={`ms-2 fw-bold ${getRiskScoreColor(creditAnalysis.riskScore)}`}>
                  {creditAnalysis.riskScore}/100
                </span>
                <span className="ms-2 badge bg-secondary">
                  Confiance: {creditAnalysis.confidenceLevel}
                </span>
              </div>
              <div>
                <strong>Raisonnement:</strong>
                <p className="mt-1 mb-0">{creditAnalysis.reasoning}</p>
              </div>
            </div>
          )}

          {request.comment && (
            <div className="alert alert-info">
              <strong>Commentaire:</strong> {request.comment}
            </div>
          )}

          {isManager && (request.status === 'PENDING' || request.status === 'UNDER_REVIEW') && (
            <div className="mt-4">
              <h5>Décision</h5>
              <div className="mb-3">
                <label className="form-label">Commentaire (optionnel)</label>
                <textarea
                  className="form-control"
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  rows={3}
                />
              </div>
              <div className="d-flex gap-2">
                <button 
                  className="btn btn-success"
                  onClick={() => handleStatusChange('ACCEPTED')}
                >
                  Accepter
                </button>
                <button 
                  className="btn btn-danger"
                  onClick={() => handleStatusChange('REJECTED')}
                >
                  Refuser
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h5>Documents</h5>
        </div>
        <div className="card-body">
          <div className="mb-3">
            <div className="d-flex gap-2 align-items-center">
              <input
                ref={fileInputRef}
                type="file"
                className="form-control"
                onChange={handleFileSelect}
              />
              <button
                type="button"
                className="btn btn-primary text-nowrap"
                onClick={handleAddDocument}
                disabled={!selectedFile || uploading}
              >
                {uploading ? 'Ajout...' : 'Ajouter'}
              </button>
            </div>
            {selectedFile && (
              <small className="text-muted d-block mt-2">
                Fichier sélectionné : {selectedFile.name}
              </small>
            )}
          </div>
          <ul className="list-group">
            {documents.map(doc => (
              <li key={doc.id} className="list-group-item d-flex justify-content-between align-items-center">
                <span>{doc.fileName}</span>
                <div className="d-flex align-items-center gap-2">
                  <span className="badge bg-secondary">{doc.fileType}</span>
                  <button
                    type="button"
                    className="btn btn-sm btn-outline-danger"
                    onClick={() => handleDeleteDocument(doc.id)}
                  >
                    Supprimer
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}

export default CreditRequestDetail
