package com.creditmanagement.service;

import com.creditmanagement.dto.DashboardStats;
import com.creditmanagement.entity.CreditRequest;
import com.creditmanagement.entity.CreditRequestStatus;
import com.creditmanagement.repository.CreditRequestRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class DashboardService {
    private final CreditRequestRepository creditRequestRepository;

    @Autowired
    public DashboardService(CreditRequestRepository creditRequestRepository) {
        this.creditRequestRepository = creditRequestRepository;
    }

    public DashboardStats getDashboardStats() {
        Long totalRequests = creditRequestRepository.count();
        Long acceptedRequests = creditRequestRepository.countByStatus(CreditRequestStatus.ACCEPTED);
        Long rejectedRequests = creditRequestRepository.countByStatus(CreditRequestStatus.REJECTED);

        List<CreditRequest> acceptedList = creditRequestRepository.findByStatus(CreditRequestStatus.ACCEPTED);
        Double totalAcceptedAmount = acceptedList.stream()
                .mapToDouble(CreditRequest::getAmount)
                .sum();

        return new DashboardStats(totalRequests, acceptedRequests, rejectedRequests, totalAcceptedAmount);
    }
}
