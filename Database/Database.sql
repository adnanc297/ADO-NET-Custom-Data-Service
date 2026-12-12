IF DB_ID('AdoNetDataServiceDb') IS NULL CREATE DATABASE AdoNetDataServiceDb;
GO
USE AdoNetDataServiceDb;
GO
IF OBJECT_ID('dbo.ProductAuditLog','U') IS NOT NULL DROP TABLE dbo.ProductAuditLog;
IF OBJECT_ID('dbo.Products','U') IS NOT NULL DROP TABLE dbo.Products;
GO
CREATE TABLE dbo.Products (
 ProductId INT IDENTITY(1,1) PRIMARY KEY,
 Name NVARCHAR(120) NOT NULL,
 Price DECIMAL(18,2) NOT NULL CHECK (Price >= 0),
 Stock INT NOT NULL CHECK (Stock >= 0)
);
CREATE TABLE dbo.ProductAuditLog (
 AuditId INT IDENTITY(1,1) PRIMARY KEY,
 ProductId INT NOT NULL,
 Action NVARCHAR(80) NOT NULL,
 Quantity INT NOT NULL,
 CreatedAt DATETIME NOT NULL DEFAULT GETDATE(),
 CONSTRAINT FK_ProductAuditLog_Products FOREIGN KEY(ProductId) REFERENCES dbo.Products(ProductId)
);
INSERT INTO dbo.Products(Name,Price,Stock) VALUES
 ('Keyboard',799.00,25),('Mouse',399.00,40),('Monitor',8999.00,10);
GO