package com.creditmanagement.controller;

import com.creditmanagement.dto.CreditAnalysisDTO;
import com.creditmanagement.entity.CreditRequest;
import com.creditmanagement.entity.CreditRequestStatus;
import com.creditmanagement.entity.User;
import com.creditmanagement.service.CreditAnalysisAIService;
import com.creditmanagement.service.CreditRequestService;
import com.creditmanagement.service.PdfService;
import com.creditmanagement.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/credit-requests")
@CrossOrigin(origins = "http://localhost:3000")
public class CreditRequestController {
    private final CreditRequestService creditRequestService;
    private final UserService userService;
    private final PdfService pdfService;
    private final CreditAnalysisAIService creditAnalysisAIService;

    @Autowired
    public CreditRequestController(CreditRequestService creditRequestService, UserService userService, PdfService pdfService, CreditAnalysisAIService creditAnalysisAIService) {
        this.creditRequestService = creditRequestService;
        this.userService = userService;
        this.pdfService = pdfService;
        this.creditAnalysisAIService = creditAnalysisAIService;
    }

    @GetMapping
    public ResponseEntity<List<CreditRequest>> getAllCreditRequests(
            @RequestParam(required = false) CreditRequestStatus status) {
        return ResponseEntity.ok(creditRequestService.getCreditRequestsByStatus(status));
    }

    @GetMapping("/{id}")
    public ResponseEntity<CreditRequest> getCreditRequestById(@PathVariable Long id) {
        return ResponseEntity.ok(creditRequestService.getCreditRequestById(id));
    }

    @PostMapping
    public ResponseEntity<CreditRequest> createCreditRequest(@RequestBody CreditRequest creditRequest, Authentication authentication) {
        User advisor = userService.getUserByUsername(authentication.getName());
        return ResponseEntity.ok(creditRequestService.createCreditRequest(creditRequest, advisor));
    }

    @PutMapping("/{id}/status")
    public ResponseEntity<CreditRequest> updateStatus(
            @PathVariable Long id,
            @RequestParam CreditRequestStatus status,
            @RequestParam(required = false) String comment,
            Authentication authentication) {
        User creditManager = userService.getUserByUsername(authentication.getName());
        return ResponseEntity.ok(creditRequestService.updateStatus(id, status, comment, creditManager));
    }

    @GetMapping("/{id}/download-pdf")
    @PreAuthorize("hasRole('CREDIT_MANAGER')")
    public ResponseEntity<byte[]> downloadPdf(@PathVariable Long id) throws Exception {
        byte[] pdfBytes = pdfService.generateCreditDecisionPdf(id);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_PDF);
        headers.setContentDispositionFormData("attachment", "decision-credit-" + id + ".pdf");

        return ResponseEntity.ok()
                .headers(headers)
                .body(pdfBytes);
    }

    @GetMapping("/{id}/analyze")
    public ResponseEntity<CreditAnalysisDTO> analyzeCreditRequest(@PathVariable Long id) {
        CreditRequest request = creditRequestService.getCreditRequestById(id);
        CreditAnalysisDTO analysis = creditAnalysisAIService.analyzeCreditRequest(request);
        return ResponseEntity.ok(analysis);
    }
}