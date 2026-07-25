package com.creditmanagement.repository;

import com.creditmanagement.entity.CreditRequest;
import com.creditmanagement.entity.CreditRequestStatus;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface CreditRequestRepository extends JpaRepository<CreditRequest, Long> {
    List<CreditRequest> findByStatus(CreditRequestStatus status);
    Long countByStatus(CreditRequestStatus status);
    List<CreditRequest> findByClientIdAndStatusInOrderByDecisionDateDesc(Long clientId, List<CreditRequestStatus> statuses);
}
