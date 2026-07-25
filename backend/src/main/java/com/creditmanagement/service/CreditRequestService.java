package com.creditmanagement.service;

import com.creditmanagement.entity.CreditRequest;
import com.creditmanagement.entity.CreditRequestStatus;
import com.creditmanagement.entity.Notification;
import com.creditmanagement.entity.User;
import com.creditmanagement.repository.CreditRequestRepository;
import com.creditmanagement.repository.NotificationRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Service
public class CreditRequestService {
    private final CreditRequestRepository creditRequestRepository;
    private final NotificationRepository notificationRepository;

    @Autowired
    public CreditRequestService(CreditRequestRepository creditRequestRepository, NotificationRepository notificationRepository) {
        this.creditRequestRepository = creditRequestRepository;
        this.notificationRepository = notificationRepository;
    }

    public List<CreditRequest> getAllCreditRequests() {
        return creditRequestRepository.findAll();
    }

    public List<CreditRequest> getCreditRequestsByStatus(CreditRequestStatus status) {
        if (status == null) {
            return getAllCreditRequests();
        }
        return creditRequestRepository.findByStatus(status);
    }

    public CreditRequest getCreditRequestById(Long id) {
        return creditRequestRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Credit request not found"));
    }

    public CreditRequest createCreditRequest(CreditRequest creditRequest, User advisor) {
        creditRequest.setAdvisor(advisor);
        creditRequest.setStatus(CreditRequestStatus.PENDING);
        creditRequest.setRequestDate(java.time.LocalDate.now());
        
        double monthlyRate = 0.05 / 12;
        double amount = creditRequest.getAmount();
        int months = creditRequest.getDurationMonths();
        double monthlyPayment = (amount * monthlyRate * Math.pow(1 + monthlyRate, months)) 
                / (Math.pow(1 + monthlyRate, months) - 1);
        creditRequest.setMonthlyPayment(Math.round(monthlyPayment * 100.0) / 100.0);
        
        return creditRequestRepository.save(creditRequest);
    }

    public CreditRequest updateStatus(Long id, CreditRequestStatus status, String comment, User creditManager) {
        CreditRequest creditRequest = getCreditRequestById(id);
        creditRequest.setStatus(status);
        creditRequest.setComment(comment);
        creditRequest.setDecisionMaker(creditManager);
        creditRequest.setDecisionDate(LocalDate.now());
        CreditRequest savedRequest = creditRequestRepository.save(creditRequest);
        
        String message = String.format("Demande de crédit #%d a été %s", 
                savedRequest.getId(), 
                status == CreditRequestStatus.ACCEPTED ? "acceptée" : "refusée");
        createNotification(creditRequest.getAdvisor(), message);
        
        return savedRequest;
    }

    private void createNotification(User user, String message) {
        Notification notification = new Notification();
        notification.setUser(user);
        notification.setMessage(message);
        notification.setCreatedAt(LocalDateTime.now());
        notificationRepository.save(notification);
    }
}