package com.creditmanagement.controller;

import com.creditmanagement.entity.Document;
import com.creditmanagement.service.DocumentService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.List;

@RestController
@RequestMapping("/api/documents")
@CrossOrigin(origins = "http://localhost:3000")
public class DocumentController {
    private final DocumentService documentService;

    @Autowired
    public DocumentController(DocumentService documentService) {
        this.documentService = documentService;
    }

    @GetMapping("/credit-request/{creditRequestId}")
    public ResponseEntity<List<Document>> getDocumentsByCreditRequestId(@PathVariable Long creditRequestId) {
        return ResponseEntity.ok(documentService.getDocumentsByCreditRequestId(creditRequestId));
    }

    @PostMapping("/upload/{creditRequestId}")
    public ResponseEntity<Document> uploadDocument(
            @PathVariable Long creditRequestId,
            @RequestParam("file") MultipartFile file) throws IOException {
        return ResponseEntity.ok(documentService.uploadDocument(creditRequestId, file));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteDocument(@PathVariable Long id) throws IOException {
        documentService.deleteDocument(id);
        return ResponseEntity.noContent().build();
    }
}
