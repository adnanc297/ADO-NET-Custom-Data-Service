namespace AdoNetDataService.Models
{
    public class StockTransferInput
    {
        public int FromProductId { get; set; }
        public int ToProductId { get; set; }
        public int Quantity { get; set; }
    }
}