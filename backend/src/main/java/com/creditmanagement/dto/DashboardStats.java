package com.creditmanagement.dto;

public class DashboardStats {
    private Long totalRequests;
    private Long acceptedRequests;
    private Long rejectedRequests;
    private Double totalAcceptedAmount;

    public DashboardStats() {}

    public DashboardStats(Long totalRequests, Long acceptedRequests, Long rejectedRequests, Double totalAcceptedAmount) {
        this.totalRequests = totalRequests;
        this.acceptedRequests = acceptedRequests;
        this.rejectedRequests = rejectedRequests;
        this.totalAcceptedAmount = totalAcceptedAmount;
    }

    public Long getTotalRequests() { return totalRequests; }
    public void setTotalRequests(Long totalRequests) { this.totalRequests = totalRequests; }
    public Long getAcceptedRequests() { return acceptedRequests; }
    public void setAcceptedRequests(Long acceptedRequests) { this.acceptedRequests = acceptedRequests; }
    public Long getRejectedRequests() { return rejectedRequests; }
    public void setRejectedRequests(Long rejectedRequests) { this.rejectedRequests = rejectedRequests; }
    public Double getTotalAcceptedAmount() { return totalAcceptedAmount; }
    public void setTotalAcceptedAmount(Double totalAcceptedAmount) { this.totalAcceptedAmount = totalAcceptedAmount; }
}
