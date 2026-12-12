# Custom ADO.NET Data Service with Caching and Web API Endpoints

An ASP.NET Web API 2 / .NET Framework 4.8 sample demonstrating a parameterized ADO.NET repository, disconnected `DataSet` retrieval, SQL transactions, JSON REST endpoints, and in-memory caching with configurable expiration.

## Requirements
- Visual Studio 2022 (ASP.NET and web development workload)
- .NET Framework 4.8 Developer Pack
- SQL Server or SQL Server Express

## Setup
1. In Visual Studio, create **ASP.NET Web Application (.NET Framework)** targeting .NET Framework 4.8 and select the **Web API** template.
2. Add the source files from this repository to the matching folders (or replace the generated files where names match).
3. Restore the NuGet packages listed in `packages.config`.
4. Run `Database/Database.sql` against your SQL Server database.
5. Update the `DefaultConnection` connection string in `Web.config` for your SQL Server instance.
6. Build and run the application.

## API endpoints
- `GET /api/products` — list products (DataSet-based disconnected retrieval; cached).
- `GET /api/products/{id}` — get one product (cached).
- `POST /api/products` — create a product.
- `PUT /api/products/{id}` — update a product.
- `DELETE /api/products/{id}` — delete a product and its audit rows in one transaction.
- `POST /api/products/transfer` — demonstrate an atomic multi-table transaction.

All API responses are JSON. Cache duration is configured by `ProductCacheSeconds` in `Web.config`.

## Implementation notes
- SQL statements use parameters; user input is not concatenated into SQL.
- `SqlDataAdapter.Fill` populates a disconnected `DataSet`.
- Multi-table writes use `SqlTransaction` with commit/rollback.
- The cache is invalidated after writes.

## Validation status
This repository contains source code and setup instructions. It has not been built or executed against your SQL Server environment; configure the connection string, then build and test the endpoints locally before treating it as production-ready.