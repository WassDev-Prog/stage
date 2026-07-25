$body = @{ 
    besoin = "En tant qu'Advisor, je veux pouvoir filtrer la liste des demandes de crédit par statut (En attente, Approuvé, Rejeté) directement depuis l'interface, afin de retrouver plus rapidement les dossiers qui nécessitent mon attention." 
    thread_id = "filtre-statut-001" 
} | ConvertTo-Json -Depth 100 -Compress

Invoke-RestMethod -Uri "http://localhost:8000/feature-dev/start" -Method POST -Body $body -ContentType "application/json"

