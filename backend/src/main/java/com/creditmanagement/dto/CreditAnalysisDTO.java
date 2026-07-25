package com.creditmanagement.dto;

public class CreditAnalysisDTO {
    private String recommendation;
    private String reasoning;
    private double riskScore;
    private String confidenceLevel;

    public CreditAnalysisDTO() {}

    public CreditAnalysisDTO(String recommendation, String reasoning, double riskScore, String confidenceLevel) {
        this.recommendation = recommendation;
        this.reasoning = reasoning;
        this.riskScore = riskScore;
        this.confidenceLevel = confidenceLevel;
    }

    public String getRecommendation() { return recommendation; }
    public void setRecommendation(String recommendation) { this.recommendation = recommendation; }

    public String getReasoning() { return reasoning; }
    public void setReasoning(String reasoning) { this.reasoning = reasoning; }

    public double getRiskScore() { return riskScore; }
    public void setRiskScore(double riskScore) { this.riskScore = riskScore; }

    public String getConfidenceLevel() { return confidenceLevel; }
    public void setConfidenceLevel(String confidenceLevel) { this.confidenceLevel = confidenceLevel; }
}
