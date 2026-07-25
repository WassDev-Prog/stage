package com.creditmanagement.entity;

import jakarta.persistence.*;
import java.time.LocalDate;

@Entity
@Table(name = "credit_requests")
public class CreditRequest {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    @JoinColumn(name = "client_id", nullable = false)
    private Client client;

    @ManyToOne
    @JoinColumn(name = "advisor_id", nullable = false)
    private User advisor;

    @Column(nullable = false)
    private Double amount;

    @Column(nullable = false)
    private Integer durationMonths;

    @Column(nullable = false)
    private String creditType;

    @Column
    private String purpose;

    @Column(nullable = false)
    private LocalDate requestDate;

    @Column(nullable = false)
    @Enumerated(EnumType.STRING)
    private CreditRequestStatus status;

    @Column
    private String comment;

    @Column
    private Double monthlyPayment;

    // New fields for decision tracking
    @ManyToOne
    @JoinColumn(name = "decision_maker_id")
    private User decisionMaker;

    @Column
    private LocalDate decisionDate;

    public CreditRequest() {}

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public Client getClient() { return client; }
    public void setClient(Client client) { this.client = client; }
    public User getAdvisor() { return advisor; }
    public void setAdvisor(User advisor) { this.advisor = advisor; }
    public Double getAmount() { return amount; }
    public void setAmount(Double amount) { this.amount = amount; }
    public Integer getDurationMonths() { return durationMonths; }
    public void setDurationMonths(Integer durationMonths) { this.durationMonths = durationMonths; }
    public String getCreditType() { return creditType; }
    public void setCreditType(String creditType) { this.creditType = creditType; }
    public String getPurpose() { return purpose; }
    public void setPurpose(String purpose) { this.purpose = purpose; }
    public LocalDate getRequestDate() { return requestDate; }
    public void setRequestDate(LocalDate requestDate) { this.requestDate = requestDate; }
    public CreditRequestStatus getStatus() { return status; }
    public void setStatus(CreditRequestStatus status) { this.status = status; }
    public String getComment() { return comment; }
    public void setComment(String comment) { this.comment = comment; }
    public Double getMonthlyPayment() { return monthlyPayment; }
    public void setMonthlyPayment(Double monthlyPayment) { this.monthlyPayment = monthlyPayment; }
    public User getDecisionMaker() { return decisionMaker; }
    public void setDecisionMaker(User decisionMaker) { this.decisionMaker = decisionMaker; }
    public LocalDate getDecisionDate() { return decisionDate; }
    public void setDecisionDate(LocalDate decisionDate) { this.decisionDate = decisionDate; }
}
