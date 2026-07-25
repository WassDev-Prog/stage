import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '../services/api'

const ClientDetail = () => {
  const { id } = useParams()
  const [client, setClient] = useState(null)
  const [decisionHistory, setDecisionHistory] = useState([])

  useEffect(() => {
    loadClient()
    loadDecisionHistory()
  }, [id])

  const loadClient = async () => {
    try {
      const response = await api.get(`/clients/${id}`)
      setClient(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const loadDecisionHistory = async () => {
    try {
      const response = await api.get(`/clients/${id}/decision-history`)
      setDecisionHistory(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const getStatusBadge = (status) => {
    const statusMap = {
      'ACCEPTED': { text: 'Accepté', class: 'bg-success' },
      'REJECTED': { text: 'Refusé', class: 'bg-danger' }
    }
    const info = statusMap[status] || { text: status, class: 'bg-secondary' }
    return <span className={`badge ${info.class}`}>{info.text}</span>
  }

  if (!client) return <div>Chargement...</div>

  return (
    <div>
      <Link to="/clients" className="btn btn-secondary mb-3">
        ← Retour
      </Link>
      
      <div className="card mb-4">
        <div className="card-header">
          <h4>{client.firstName} {client.lastName}</h4>
        </div>
        <div className="card-body">
          <div className="row">
            <div className="col-md-6">
              <p><strong>CIN:</strong> {client.cin}</p>
              <p><strong>Date de naissance:</strong> {client.birthDate}</p>
              <p><strong>Email:</strong> {client.email}</p>
              <p><strong>Téléphone:</strong> {client.phone}</p>
              <p><strong>Adresse:</strong> {client.address}</p>
            </div>
            <div className="col-md-6">
              <p><strong>Profession:</strong> {client.profession}</p>
              <p><strong>Employeur:</strong> {client.employer}</p>
              <p><strong>Salaire:</strong> {client.income?.toLocaleString()} Dhs</p>
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h5>Historique des décisions de crédit</h5>
        </div>
        <div className="card-body">
          {decisionHistory.length === 0 ? (
            <p className="text-muted">Aucune décision enregistrée</p>
          ) : (
            <div className="table-responsive">
              <table className="table table-striped">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Montant</th>
                    <th>Statut</th>
                  </tr>
                </thead>
                <tbody>
                  {decisionHistory.map((decision, index) => (
                    <tr key={index}>
                      <td>{new Date(decision.decisionDate).toLocaleDateString('fr-FR')}</td>
                      <td>{decision.amount?.toLocaleString()} Dhs</td>
                      <td>{getStatusBadge(decision.status)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default ClientDetail
