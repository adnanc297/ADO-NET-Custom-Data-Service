# Custom ADO.NET Data Service with Caching and Web API Endpoints

An ASP.NET Web API 2 / .NET Framework 4.8 sample implementing a parameterized ADO.NET repository, disconnected DataSet retrieval, SQL transactions, JSON REST endpoints, and configurable in-memory caching.

## Requirements
- Visual Studio 2022 with the ASP.NET and web development workload
- .NET Framework 4.8 Developer Pack
- SQL Server / SQL Server Express / LocalDB

## Setup
1. In Visual Studio, create **ASP.NET Web Application (.NET Framework)** targeting **.NET Framework 4.8**, and select the **Web API** template.
2. Add the folders and source files from this repository to the project. Keep the namespaces shown in the files.
3. Install/restore the NuGet packages listed in `packages.config` (Web API 2 and Newtonsoft.Json).
4. Open `Database/Database.sql` in SQL Server Management Studio and execute it. It creates the `AdoNetDataServiceDb` database and sample products.
5. Copy the connection-string and app-setting entries from `Web.config.example` into the generated project's `Web.config`. Change the server name if you are not using LocalDB.
6. Build and run the Web API project.

## REST endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/products` | List products; retrieved through SqlDataAdapter into a disconnected DataSet and cached |
| GET | `/api/products/{id}` | Retrieve one product |
| POST | `/api/products` | Create a product |
| PUT | `/api/products/{id}` | Update a product |
| DELETE | `/api/products/{id}` | Delete a product and related audit rows in a transaction |
| POST | `/api/products/transfer` | Transfer stock between two products atomically |

Example POST body:
```json
{ "name": "USB Hub", "price": 599.00, "stock": 15 }
```

Example stock-transfer body:
```json
{ "fromProductId": 1, "toProductId": 2, "quantity": 3 }
```

## How the requirements are met
- **CRUD repository:** `Repositories/ProductRepository.cs` performs create, read, update, and delete using `SqlConnection` and parameterized `SqlCommand` statements.
- **Disconnected data:** `GetAll()` uses `SqlDataAdapter.Fill()` to populate a `DataSet`.
- **Transactions:** delete and stock transfer use `SqlTransaction`, committing only when all operations succeed and rolling back on exceptions.
- **Web API / JSON:** `Controllers/ProductsController.cs` exposes REST endpoints; `App_Start/WebApiConfig.cs` enables attribute routing and JSON responses.
- **Caching:** `Services/ProductCache.cs` uses `MemoryCache`; expiration is configurable through `ProductCacheSeconds` in Web.config. Product-list cache is cleared after write operations.

## Validation
The source and configuration templates are provided, but this repository has not been built or run against your local SQL Server/Visual Studio setup. Follow the setup steps and test the endpoints in your environment before production use.
