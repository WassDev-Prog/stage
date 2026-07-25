package com.creditmanagement.service;

import com.creditmanagement.dto.CreditDecisionHistoryDTO;
import com.creditmanagement.entity.Client;
import com.creditmanagement.entity.CreditRequest;
import com.creditmanagement.entity.CreditRequestStatus;
import com.creditmanagement.repository.ClientRepository;
import com.creditmanagement.repository.CreditRequestRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.Arrays;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class ClientService {
    private final ClientRepository clientRepository;
    private final CreditRequestRepository creditRequestRepository;

    @Autowired
    public ClientService(ClientRepository clientRepository, CreditRequestRepository creditRequestRepository) {
        this.clientRepository = clientRepository;
        this.creditRequestRepository = creditRequestRepository;
    }

    public List<Client> getAllClients() {
        return clientRepository.findAll();
    }

    public Client getClientById(Long id) {
        return clientRepository.findById(id).orElseThrow(() -> new RuntimeException("Client not found"));
    }

    public Client createClient(Client client) {
        return clientRepository.save(client);
    }

    public Client updateClient(Long id, Client clientDetails) {
        Client client = getClientById(id);
        client.setCin(clientDetails.getCin());
        client.setFirstName(clientDetails.getFirstName());
        client.setLastName(clientDetails.getLastName());
        client.setBirthDate(clientDetails.getBirthDate());
        client.setEmail(clientDetails.getEmail());
        client.setPhone(clientDetails.getPhone());
        client.setAddress(clientDetails.getAddress());
        client.setProfession(clientDetails.getProfession());
        client.setIncome(clientDetails.getIncome());
        client.setEmployer(clientDetails.getEmployer());
        return clientRepository.save(client);
    }

    public void deleteClient(Long id) {
        clientRepository.deleteById(id);
    }

    public List<CreditDecisionHistoryDTO> getCreditDecisionHistory(Long clientId) {
        // Check if client exists
        getClientById(clientId);
        
        List<CreditRequestStatus> decisionStatuses = Arrays.asList(
            CreditRequestStatus.ACCEPTED, 
            CreditRequestStatus.REJECTED
        );
        
        List<CreditRequest> creditRequests = creditRequestRepository
            .findByClientIdAndStatusInOrderByDecisionDateDesc(clientId, decisionStatuses);
        
        return creditRequests.stream()
            .map(request -> new CreditDecisionHistoryDTO(
                request.getDecisionDate(),
                request.getAmount(),
                request.getStatus().toString()
            ))
            .collect(Collectors.toList());
    }
}
