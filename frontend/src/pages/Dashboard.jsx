import { useState, useEffect } from 'react'
import api from '../services/api'
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement } from 'chart.js'
import { Bar, Doughnut } from 'react-chartjs-2'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
)

const Dashboard = () => {
  const [stats, setStats] = useState(null)

  useEffect(() => {
    loadStats()
  }, [])

  const loadStats = async () => {
    try {
      const response = await api.get('/dashboard')
      setStats(response.data)
    } catch (error) {
      console.error('Erreur lors du chargement des statistiques:', error)
    }
  }

  if (!stats) return <div>Chargement...</div>

  const doughnutData = {
    labels: ['Acceptées', 'Refusées', 'En attente'],
    datasets: [
      {
        data: [
          stats.acceptedRequests,
          stats.rejectedRequests,
          stats.totalRequests - stats.acceptedRequests - stats.rejectedRequests
        ],
        backgroundColor: ['#28a745', '#dc3545', '#ffc107'],
      },
    ],
  }

  return (
    <div>
      <h2 className="mb-4">Tableau de bord</h2>
      
      <div className="row mb-4">
        <div className="col-md-3">
          <div className="card bg-primary text-white mb-3">
            <div className="card-body">
              <h5 className="card-title">Demandes totales</h5>
              <h2 className="card-text">{stats.totalRequests}</h2>
            </div>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card bg-success text-white mb-3">
            <div className="card-body">
              <h5 className="card-title">Acceptées</h5>
              <h2 className="card-text">{stats.acceptedRequests}</h2>
            </div>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card bg-danger text-white mb-3">
            <div className="card-body">
              <h5 className="card-title">Refusées</h5>
              <h2 className="card-text">{stats.rejectedRequests}</h2>
            </div>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card bg-info text-white mb-3">
            <div className="card-body">
              <h5 className="card-title">Montant total accordé</h5>
              <h2 className="card-text">{stats.totalAcceptedAmount?.toLocaleString()} Dhs</h2>
            </div>
          </div>
        </div>
      </div>

      <div className="row">
        <div className="col-md-6">
          <div className="card">
            <div className="card-body">
            <h5 className="card-title">Répartition des demandes</h5>
            <Doughnut data={doughnutData} />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
