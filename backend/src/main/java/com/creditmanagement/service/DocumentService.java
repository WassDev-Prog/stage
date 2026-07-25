package com.creditmanagement.service;

import com.creditmanagement.entity.Document;
import com.creditmanagement.entity.CreditRequest;
import com.creditmanagement.repository.DocumentRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;
import java.util.UUID;

@Service
public class DocumentService {
    private final DocumentRepository documentRepository;
    private final CreditRequestService creditRequestService;

    @Autowired
    public DocumentService(DocumentRepository documentRepository, CreditRequestService creditRequestService) {
        this.documentRepository = documentRepository;
        this.creditRequestService = creditRequestService;
    }

    private static final String UPLOAD_DIR = "uploads";

    private Path getUploadDirectory() throws IOException {
        Path uploadDir = Paths.get(System.getProperty("user.dir"), UPLOAD_DIR);
        Files.createDirectories(uploadDir);
        return uploadDir;
    }

    public List<Document> getDocumentsByCreditRequestId(Long creditRequestId) {
        return documentRepository.findByCreditRequestId(creditRequestId);
    }

    public Document uploadDocument(Long creditRequestId, MultipartFile file) throws IOException {
        CreditRequest creditRequest = creditRequestService.getCreditRequestById(creditRequestId);

        Path uploadDir = getUploadDirectory();
        String fileName = UUID.randomUUID() + "_" + file.getOriginalFilename();
        Path filePath = uploadDir.resolve(fileName);
        file.transferTo(filePath);

        Document document = new Document();
        document.setCreditRequest(creditRequest);
        document.setFileName(file.getOriginalFilename());
        document.setFileType(file.getContentType());
        document.setFilePath(filePath.toString());

        return documentRepository.save(document);
    }

    public void deleteDocument(Long id) throws IOException {
        Document document = documentRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Document not found"));

        Path filePath = Paths.get(document.getFilePath());
        Files.deleteIfExists(filePath);
        documentRepository.delete(document);
    }
}
