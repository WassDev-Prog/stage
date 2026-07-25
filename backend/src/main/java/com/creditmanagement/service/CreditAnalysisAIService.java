package com.creditmanagement.service;

import com.creditmanagement.dto.CreditAnalysisDTO;
import com.creditmanagement.entity.CreditRequest;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;

@Service
public class CreditAnalysisAIService {

    @Value("${ai.service.url:http://localhost:8000}")
    private String aiServiceUrl;

    private final RestTemplate restTemplate;
    private final ObjectMapper objectMapper;

    public CreditAnalysisAIService() {
        this.restTemplate = new RestTemplate();
        this.objectMapper = new ObjectMapper();
    }

    public CreditAnalysisDTO analyzeCreditRequest(CreditRequest creditRequest) {
        try {
            String requestBody = String.format(
                "{\"income\":%f,\"amount\":%f,\"duration_months\":%d,\"monthly_payment\":%f,\"purpose\":\"%s\",\"credit_history\":\"%s\",\"employment_status\":\"%s\"}",
                creditRequest.getClient().getIncome(),
                creditRequest.getAmount(),
                creditRequest.getDurationMonths(),
                creditRequest.getMonthlyPayment(),
                creditRequest.getPurpose() != null ? creditRequest.getPurpose() : "Non spécifié",
                creditRequest.getClient().getCreditHistory() != null ? creditRequest.getClient().getCreditHistory() : "Non spécifié",
                creditRequest.getClient().getEmploymentStatus() != null ? creditRequest.getClient().getEmploymentStatus() : "Non spécifié"
            );

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<String> entity = new HttpEntity<>(requestBody, headers);

            String response = restTemplate.postForObject(
                aiServiceUrl + "/analyze",
                entity,
                String.class
            );

            // Parser la réponse JSON
            JsonNode root = objectMapper.readTree(response);
            
            String recommendation = root.get("recommendation").asText();
            String reasoning = root.get("reasoning").asText();
            double riskScore = root.get("risk_score").asDouble();
            String confidenceLevel = root.get("confidence_level").asText();

            return new CreditAnalysisDTO(recommendation, reasoning, riskScore, confidenceLevel);

        } catch (Exception e) {
            System.err.println("Erreur lors de l'appel au service AI: " + e.getMessage());
            System.err.println("Utilisation de l'analyse basée sur les règles en fallback");
            return analyzeWithRules(creditRequest);
        }
    }
    
    private CreditAnalysisDTO analyzeWithRules(CreditRequest creditRequest) {
        // Logique d'analyse basée sur des règles métier (fallback)
        double income = creditRequest.getClient().getIncome();
        double amount = creditRequest.getAmount();
        int duration = creditRequest.getDurationMonths();
        double monthlyPayment = creditRequest.getMonthlyPayment();

        // Calcul du ratio dette/revenu
        double debtToIncomeRatio = (monthlyPayment / income) * 100;

        // Évaluation du risque
        double riskScore;
        String recommendation;
        String reasoning;
        String confidenceLevel;

        if (debtToIncomeRatio <= 30 && amount <= income * 5) {
            riskScore = 20;
            recommendation = "ACCEPTER";
            reasoning = String.format("Le ratio dette/revenu est de %.1f%% (inférieur à 30%%), et le montant demandé représente %.1f fois le revenu annuel. Le profil est faible risque.", 
                debtToIncomeRatio, (amount / income));
            confidenceLevel = "ÉLEVÉ";
        } else if (debtToIncomeRatio <= 40 && amount <= income * 7) {
            riskScore = 50;
            recommendation = "ACCEPTER AVEC RESERVES";
            reasoning = String.format("Le ratio dette/revenu est de %.1f%% (modéré), et le montant demandé représente %.1f fois le revenu annuel. Une vigilance est recommandée.", 
                debtToIncomeRatio, (amount / income));
            confidenceLevel = "MODÉRÉ";
        } else {
            riskScore = 80;
            recommendation = "REFUSER";
            reasoning = String.format("Le ratio dette/revenu est de %.1f%% (élevé), et le montant demandé représente %.1f fois le revenu annuel. Le risque est trop important.", 
                debtToIncomeRatio, (amount / income));
            confidenceLevel = "ÉLEVÉ";
        }

        return new CreditAnalysisDTO(recommendation, reasoning, riskScore, confidenceLevel);
    }
}
