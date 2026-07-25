 package com.creditmanagement.dto;

import java.time.LocalDate;

public class CreditDecisionHistoryDTO {
    private LocalDate decisionDate;
    private Double amount;
    private String status;

    public CreditDecisionHistoryDTO() {}

    public CreditDecisionHistoryDTO(LocalDate decisionDate, Double amount, String status) {
        this.decisionDate = decisionDate;
        this.amount = amount;
        this.status = status;
    }

    public LocalDate getDecisionDate() { return decisionDate; }
    public void setDecisionDate(LocalDate decisionDate) { this.decisionDate = decisionDate; }
    public Double getAmount() { return amount; }
    public void setAmount(Double amount) { this.amount = amount; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
}
