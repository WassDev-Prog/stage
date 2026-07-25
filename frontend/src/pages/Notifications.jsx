import { useState, useEffect } from 'react'
import api from '../services/api'

const Notifications = () => {
  const [notifications, setNotifications] = useState([])

  useEffect(() => {
    loadNotifications()
  }, [])

  const loadNotifications = async () => {
    try {
      const response = await api.get('/notifications')
      setNotifications(response.data)
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  const markAsRead = async (id) => {
    try {
      await api.put(`/notifications/${id}/read`)
      loadNotifications()
    } catch (error) {
      console.error('Erreur:', error)
    }
  }

  return (
    <div>
      <h2 className="mb-4">Notifications</h2>
      
      <div className="card">
        <div className="card-body">
          {notifications.length === 0 ? (
            <p className="text-muted">Aucune notification</p>
          ) : (
            <div className="list-group">
              {notifications.map(notif => (
                <div 
                  key={notif.id} 
                  className={`list-group-item list-group-item-action ${!notif.read ? 'list-group-item-info' : ''}`}
                  onClick={() => !notif.read && markAsRead(notif.id)}
                >
                  <div className="d-flex justify-content-between">
                    <div>
                      <p className="mb-1"><strong>{notif.message}</strong></p>
                      <small className="text-muted">{notif.createdAt}</small>
                    </div>
                    {!notif.read && (
                      <span className="badge bg-primary align-self-start">Nouveau</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Notifications
