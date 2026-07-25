import { useState, useEffect } from 'react'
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
  const [filteredRequests, setFilteredRequests] = useState([])

  useEffect(() => {
    loadRequests()
  }, [statusFilter])

  const loadRequests = async () => {
    try {
      const params = statusFilter ? { status: statusFilter } : {}
      const response = await api.get('/api/credit-requests', { params })
      setRequests(response.data)
      setFilteredRequests(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const handleStatusFilter = (e) => {
    const selectedStatus = e.target.value
    setStatusFilter(selectedStatus)
    if (selectedStatus === '') {
      setFilteredRequests(requests)
    } else {
      const filtered = requests.filter((request) => request.status === selectedStatus)
      setFilteredRequests(filtered)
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
            onChange={handleStatusFilter}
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
              {filteredRequests.map((request) => {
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
                      <span className={`badge ${statusInfo.class}`} 
                      >
                        {statusInfo.text}
                      </span>
                    </td>
                    <td>
                      <Link to={`/credit-requests/${request.id}`} className="btn btn-sm btn-info">
                        Voir
                      </Link>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default CreditRequests