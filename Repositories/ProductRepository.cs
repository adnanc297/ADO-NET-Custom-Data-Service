using System;
using System.Collections.Generic;
using System.Configuration;
using System.Data;
using System.Data.SqlClient;
using AdoNetDataService.Models;

namespace AdoNetDataService.Repositories
{
    public class ProductRepository
    {
        private readonly string _connectionString;
        public ProductRepository()
        {
            _connectionString = ConfigurationManager.ConnectionStrings["DefaultConnection"].ConnectionString;
        }

        public IList<Product> GetAll()
        {
            var result = new List<Product>();
            using (var connection = new SqlConnection(_connectionString))
            using (var adapter = new SqlDataAdapter("SELECT ProductId, Name, Price, Stock FROM dbo.Products ORDER BY ProductId", connection))
            {
                var data = new DataSet();
                adapter.Fill(data, "Products");
                foreach (DataRow row in data.Tables["Products"].Rows)
                    result.Add(new Product { ProductId = Convert.ToInt32(row["ProductId"]), Name = Convert.ToString(row["Name"]), Price = Convert.ToDecimal(row["Price"]), Stock = Convert.ToInt32(row["Stock"]) });
            }
            return result;
        }

        public Product GetById(int id)
        {
            using (var connection = new SqlConnection(_connectionString))
            using (var command = new SqlCommand("SELECT ProductId, Name, Price, Stock FROM dbo.Products WHERE ProductId=@id", connection))
            {
                command.Parameters.Add("@id", SqlDbType.Int).Value = id;
                connection.Open();
                using (var reader = command.ExecuteReader())
                    return reader.Read() ? Map(reader) : null;
            }
        }

        public int Create(ProductInput input)
        {
            using (var connection = new SqlConnection(_connectionString))
            using (var command = new SqlCommand("INSERT INTO dbo.Products(Name,Price,Stock) VALUES(@name,@price,@stock); SELECT CAST(SCOPE_IDENTITY() AS int);", connection))
            {
                AddInput(command, input); connection.Open(); return (int)command.ExecuteScalar();
            }
        }

        public bool Update(int id, ProductInput input)
        {
            using (var connection = new SqlConnection(_connectionString))
            using (var command = new SqlCommand("UPDATE dbo.Products SET Name=@name, Price=@price, Stock=@stock WHERE ProductId=@id", connection))
            {
                AddInput(command, input); command.Parameters.Add("@id", SqlDbType.Int).Value = id;
                connection.Open(); return command.ExecuteNonQuery() == 1;
            }
        }

        public bool Delete(int id)
        {
            using (var connection = new SqlConnection(_connectionString))
            {
                connection.Open();
                using (var transaction = connection.BeginTransaction())
                {
                    try
                    {
                        using (var audit = new SqlCommand("DELETE FROM dbo.ProductAuditLog WHERE ProductId=@id", connection, transaction))
                        { audit.Parameters.Add("@id", SqlDbType.Int).Value = id; audit.ExecuteNonQuery(); }
                        int affected;
                        using (var product = new SqlCommand("DELETE FROM dbo.Products WHERE ProductId=@id", connection, transaction))
                        { product.Parameters.Add("@id", SqlDbType.Int).Value = id; affected = product.ExecuteNonQuery(); }
                        transaction.Commit(); return affected == 1;
                    }
                    catch { transaction.Rollback(); throw; }
                }
            }
        }

        public void TransferStock(int fromId, int toId, int quantity)
        {
            if (quantity <= 0 || fromId == toId) throw new ArgumentException("Use a positive quantity and two different products.");
            using (var connection = new SqlConnection(_connectionString))
            {
                connection.Open();
                using (var transaction = connection.BeginTransaction())
                {
                    try
                    {
                        using (var take = new SqlCommand("UPDATE dbo.Products SET Stock=Stock-@q WHERE ProductId=@id AND Stock>=@q", connection, transaction))
                        {
                            take.Parameters.Add("@q", SqlDbType.Int).Value = quantity; take.Parameters.Add("@id", SqlDbType.Int).Value = fromId;
                            if (take.ExecuteNonQuery() != 1) throw new InvalidOperationException("Source product missing or insufficient stock.");
                        }
                        using (var give = new SqlCommand("UPDATE dbo.Products SET Stock=Stock+@q WHERE ProductId=@id", connection, transaction))
                        {
                            give.Parameters.Add("@q", SqlDbType.Int).Value = quantity; give.Parameters.Add("@id", SqlDbType.Int).Value = toId;
                            if (give.ExecuteNonQuery() != 1) throw new InvalidOperationException("Destination product not found.");
                        }
                        using (var log = new SqlCommand("INSERT INTO dbo.ProductAuditLog(ProductId,Action,Quantity,CreatedAt) VALUES(@id,'Stock transfer',@q,GETDATE())", connection, transaction))
                        { log.Parameters.Add("@id", SqlDbType.Int).Value = fromId; log.Parameters.Add("@q", SqlDbType.Int).Value = quantity; log.ExecuteNonQuery(); }
                        transaction.Commit();
                    }
                    catch { transaction.Rollback(); throw; }
                }
            }
        }

        private static void AddInput(SqlCommand command, ProductInput input)
        {
            command.Parameters.Add("@name", SqlDbType.NVarChar, 120).Value = input.Name;
            command.Parameters.Add("@price", SqlDbType.Decimal).Value = input.Price;
            command.Parameters["@price"].Precision = 18; command.Parameters["@price"].Scale = 2;
            command.Parameters.Add("@stock", SqlDbType.Int).Value = input.Stock;
        }
        private static Product Map(IDataRecord row)
        {
            return new Product { ProductId = Convert.ToInt32(row["ProductId"]), Name = Convert.ToString(row["Name"]), Price = Convert.ToDecimal(row["Price"]), Stock = Convert.ToInt32(row["Stock"]) };
        }
    }
}