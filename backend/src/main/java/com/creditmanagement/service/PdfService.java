package com.creditmanagement.service;

import com.itextpdf.io.font.constants.StandardFonts;
import com.itextpdf.kernel.colors.DeviceRgb;
import com.itextpdf.kernel.font.PdfFont;
import com.itextpdf.kernel.font.PdfFontFactory;
import com.itextpdf.kernel.pdf.PdfDocument;
import com.itextpdf.kernel.pdf.PdfWriter;
import com.itextpdf.layout.Document;
import com.itextpdf.layout.element.Cell;
import com.itextpdf.layout.element.Paragraph;
import com.itextpdf.layout.element.Table;
import com.itextpdf.layout.properties.HorizontalAlignment;
import com.itextpdf.layout.properties.TextAlignment;
import com.itextpdf.layout.properties.UnitValue;
import com.creditmanagement.entity.CreditRequest;
import com.creditmanagement.entity.CreditRequestStatus;
import org.springframework.stereotype.Service;

import java.io.ByteArrayOutputStream;
import java.text.NumberFormat;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

@Service
public class PdfService {

    private final CreditRequestService creditRequestService;

    public PdfService(CreditRequestService creditRequestService) {
        this.creditRequestService = creditRequestService;
    }

    public byte[] generateCreditDecisionPdf(Long requestId) throws Exception {
        CreditRequest creditRequest = creditRequestService.getCreditRequestById(requestId);
        if (creditRequest.getStatus() == CreditRequestStatus.PENDING) {
            throw new RuntimeException("Cannot generate PDF for pending request");
        }

        ByteArrayOutputStream outputStream = new ByteArrayOutputStream();
        PdfWriter writer = new PdfWriter(outputStream);
        PdfDocument pdfDoc = new PdfDocument(writer);
        Document document = new Document(pdfDoc);

        PdfFont boldFont = PdfFontFactory.createFont(StandardFonts.HELVETICA_BOLD);
        PdfFont regularFont = PdfFontFactory.createFont(StandardFonts.HELVETICA);

        // Bank header
        Paragraph bankTitle = new Paragraph("AttijariWafa Bank")
                .setFont(boldFont)
                .setFontSize(20)
                .setTextAlignment(TextAlignment.CENTER)
                .setMarginBottom(15);
        document.add(bankTitle);

        // Title depending on status
        String statusText = creditRequest.getStatus() == CreditRequestStatus.ACCEPTED 
                ? "DÉCISION DE CRÉDIT : ACCEPTÉE" 
                : "DÉCISION DE CRÉDIT : REFUSÉE";
        Paragraph decisionTitle = new Paragraph(statusText)
                .setFont(boldFont)
                .setFontSize(16)
                .setTextAlignment(TextAlignment.CENTER)
                .setFontColor(creditRequest.getStatus() == CreditRequestStatus.ACCEPTED 
                        ? new DeviceRgb(40, 167, 69) 
                        : new DeviceRgb(220, 53, 69))
                .setMarginBottom(10);
        document.add(decisionTitle);

        // Date
        DateTimeFormatter dateFormatter = DateTimeFormatter.ofPattern("dd/MM/yyyy");
        String dateStr = creditRequest.getDecisionDate() != null 
                ? creditRequest.getDecisionDate().format(dateFormatter) 
                : java.time.LocalDate.now().format(dateFormatter);
        Paragraph dateParagraph = new Paragraph("Date : " + dateStr)
                .setFont(regularFont)
                .setFontSize(12)
                .setMarginBottom(10);
        document.add(dateParagraph);

        // Client info section
        document.add(new Paragraph("INFORMATIONS CLIENT")
                .setFont(boldFont)
                .setFontSize(14)
                .setMarginTop(10)
                .setMarginBottom(5));

        Table clientTable = new Table(UnitValue.createPercentArray(new float[]{3, 7}))
                .useAllAvailableWidth()
                .setMarginBottom(10);

        addCell(clientTable, "Nom :", creditRequest.getClient().getLastName(), boldFont, regularFont);
        addCell(clientTable, "Prénom :", creditRequest.getClient().getFirstName(), boldFont, regularFont);
        addCell(clientTable, "CIN :", creditRequest.getClient().getCin(), boldFont, regularFont);
        addCell(clientTable, "Date de naissance :", creditRequest.getClient().getBirthDate().format(dateFormatter), boldFont, regularFont);
        addCell(clientTable, "Adresse :", creditRequest.getClient().getAddress(), boldFont, regularFont);
        addCell(clientTable, "Téléphone :", creditRequest.getClient().getPhone(), boldFont, regularFont);
        addCell(clientTable, "Profession :", creditRequest.getClient().getProfession(), boldFont, regularFont);
        addCell(clientTable, "Salaire :", formatCurrency(creditRequest.getClient().getIncome()), boldFont, regularFont);
        addCell(clientTable, "Employeur :", creditRequest.getClient().getEmployer(), boldFont, regularFont);

        document.add(clientTable);

        // Financial info section
        document.add(new Paragraph("INFORMATIONS FINANCIÈRES")
                .setFont(boldFont)
                .setFontSize(14)
                .setMarginTop(10)
                .setMarginBottom(5));

        Table financeTable = new Table(UnitValue.createPercentArray(new float[]{3, 7}))
                .useAllAvailableWidth()
                .setMarginBottom(10);

        addCell(financeTable, "Type de crédit :", creditRequest.getCreditType(), boldFont, regularFont);
        addCell(financeTable, "Montant demandé :", formatCurrency(creditRequest.getAmount()), boldFont, regularFont);
        addCell(financeTable, "Durée :", creditRequest.getDurationMonths() + " mois", boldFont, regularFont);
        addCell(financeTable, "Mensualité :", formatCurrency(creditRequest.getMonthlyPayment()), boldFont, regularFont);
        addCell(financeTable, "Date de demande :", creditRequest.getRequestDate().format(dateFormatter), boldFont, regularFont);

        document.add(financeTable);

        // Ajouter un espace important pour pousser la signature en bas de la page
        Paragraph space = new Paragraph();
        space.setMarginTop(100); // Espace de 100 points
        document.add(space);

        // Signature section
        document.add(new Paragraph("Signature du client")
                .setFont(boldFont)
                .setFontSize(14)
                .setMarginTop(10)
                .setMarginBottom(10));

        Table signatureTable = new Table(UnitValue.createPercentArray(1))
                .useAllAvailableWidth()
                .setHorizontalAlignment(HorizontalAlignment.RIGHT);

        signatureTable.addCell(new Cell()
                .add(new Paragraph("________________________").setFont(regularFont).setFontSize(12))
                .setBorder(null)
                .setTextAlignment(TextAlignment.RIGHT)
                .setMarginTop(20));

        document.add(signatureTable);

        document.close();
        return outputStream.toByteArray();
    }

    private void addCell(Table table, String label, String value, PdfFont boldFont, PdfFont regularFont) {
        table.addCell(new Cell()
                .add(new Paragraph(label).setFont(boldFont).setFontSize(12))
                .setPadding(2));
        table.addCell(new Cell()
                .add(new Paragraph(value).setFont(regularFont).setFontSize(12))
                .setPadding(2));
    }

    private String formatCurrency(Double amount) {
        NumberFormat numberFormat = NumberFormat.getNumberInstance(Locale.FRANCE);
        numberFormat.setMinimumFractionDigits(2);
        numberFormat.setMaximumFractionDigits(2);
        return numberFormat.format(amount) + " Dhs";
    }
}
