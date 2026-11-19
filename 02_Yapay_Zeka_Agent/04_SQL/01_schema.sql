CREATE DATABASE IF NOT EXISTS sap_audit_lab
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE sap_audit_lab;

CREATE TABLE IF NOT EXISTS purchase_orders (
  po_id VARCHAR(20) PRIMARY KEY,
  vendor_id VARCHAR(20) NOT NULL,
  po_date DATE NOT NULL,
  expected_gross_amount DECIMAL(14,2) NOT NULL,
  currency CHAR(3) NOT NULL
);

CREATE TABLE IF NOT EXISTS invoices (
  invoice_id VARCHAR(20) PRIMARY KEY,
  vendor_id VARCHAR(20) NOT NULL,
  vendor_invoice_no VARCHAR(40) NOT NULL,
  po_id VARCHAR(20) NULL,
  invoice_date DATE NOT NULL,
  due_date DATE NOT NULL,
  gross_amount DECIMAL(14,2) NOT NULL,
  currency CHAR(3) NOT NULL,
  approved_by VARCHAR(20) NULL,
  approval_limit DECIMAL(14,2) NOT NULL,
  approved_at DATE NULL,
  paid_amount DECIMAL(14,2) NOT NULL DEFAULT 0,
  payment_date DATE NULL,
  payment_reference VARCHAR(30) NULL,
  document_status VARCHAR(20) NOT NULL,
  CONSTRAINT fk_invoice_po FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id),
  INDEX idx_vendor_invoice (vendor_id, vendor_invoice_no),
  INDEX idx_invoice_date (invoice_date),
  INDEX idx_invoice_po (po_id)
);
