import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'

const NewCreditRequest = () => {
  const [clients, setClients] = useState([])
  const [formData, setFormData] = useState({
    client: null,
    amount: '',
    durationMonths: '',
    creditType: 'Personnel'
  })
  const [calculations, setCalculations] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    loadClients()
  }, [])

  useEffect(() => {
    if (formData.amount && formData.durationMonths) {
      calculatePayment()
    }
  }, [formData.amount, formData.durationMonths])

  const loadClients = async () => {
    try {
      const response = await api.get('/clients')
      setClients(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const calculatePayment = () => {
    const amount = parseFloat(formData.amount)
    const months = parseInt(formData.durationMonths)
    const monthlyRate = 0.05 / 12
    
    const monthlyPayment = (amount * monthlyRate * Math.pow(1 + monthlyRate, months)) 
      / (Math.pow(1 + monthlyRate, months) - 1)
    const totalAmount = monthlyPayment * months
    const interest = totalAmount - amount

    setCalculations({
      monthlyPayment: Math.round(monthlyPayment * 100) / 100,
      totalAmount: Math.round(totalAmount * 100) / 100,
      interest: Math.round(interest * 100) / 100
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await api.post('/credit-requests', {
        ...formData,
        client: { id: formData.client }
      })
      navigate('/credit-requests')
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  return (
    <div>
      <h2 className="mb-4">Nouvelle demande de crédit</h2>
      
      <div className="card">
        <div className="card-body">
          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label">Client</label>
              <select
                className="form-select"
                value={formData.client || ''}
                onChange={(e) => setFormData({...formData, client: e.target.value})}
                required
              >
                <option value="">Sélectionner un client</option>
                {clients.map(client => (
                  <option key={client.id} value={client.id}>
                    {client.firstName} {client.lastName}
                  </option>
                ))}
              </select>
            </div>

            <div className="mb-3">
              <label className="form-label">Type de crédit</label>
              <select
                className="form-select"
                value={formData.creditType}
                onChange={(e) => setFormData({...formData, creditType: e.target.value})}
              >
                <option value="Personnel">Prêt personnel</option>
                <option value="Immobilier">Prêt immobilier</option>
                <option value="Auto">Prêt auto</option>
              </select>
            </div>

            <div className="row">
              <div className="col-md-6">
                <div className="mb-3">
                  <label className="form-label">Montant (Dhs)</label>
                  <input
                    type="number"
                    className="form-control"
                    value={formData.amount}
                    onChange={(e) => setFormData({...formData, amount: e.target.value})}
                    required
                  />
                </div>
              </div>
              <div className="col-md-6">
                <div className="mb-3">
                  <label className="form-label">Durée (mois)</label>
                  <input
                    type="number"
                    className="form-control"
                    value={formData.durationMonths}
                    onChange={(e) => setFormData({...formData, durationMonths: e.target.value})}
                    required
                  />
                </div>
              </div>
            </div>

            {calculations && (
              <div className="alert alert-info">
                <h5>Calculs automatiques:</h5>
                <p>Mensualité: <strong>{calculations.monthlyPayment.toLocaleString()} Dhs</strong></p>
                <p>Montant total: <strong>{calculations.totalAmount.toLocaleString()} Dhs</strong></p>
                <p>Intérêts: <strong>{calculations.interest.toLocaleString()} Dhs</strong></p>
              </div>
            )}

            <button type="submit" className="btn btn-primary">
              Créer la demande
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}

export default NewCreditRequest
