using System.ComponentModel.DataAnnotations;

namespace AdoNetDataService.Models
{
    public class ProductInput
    {
        [Required, StringLength(100)]
        public string Name { get; set; }
        [Range(typeof(decimal), "0.01", "999999999")]
        public decimal Price { get; set; }
        [Range(0, int.MaxValue)]
        public int Stock { get; set; }
    }
}