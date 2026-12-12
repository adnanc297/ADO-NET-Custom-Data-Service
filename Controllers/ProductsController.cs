using System;
using System.Configuration;
using System.Web.Http;
using AdoNetDataService.Models;
using AdoNetDataService.Repositories;
using AdoNetDataService.Services;

namespace AdoNetDataService.Controllers
{
    [RoutePrefix("api/products")]
    public class ProductsController : ApiController
    {
        private readonly ProductRepository _repository = new ProductRepository();
        private readonly ProductCache _cache = new ProductCache(GetCacheSeconds());

        private static int GetCacheSeconds()
        {
            int seconds;
            return int.TryParse(ConfigurationManager.AppSettings["ProductCacheSeconds"], out seconds) ? Math.Max(1, seconds) : 60;
        }

        [HttpGet, Route("")]
        public IHttpActionResult GetAll()
        {
            return Ok(_cache.GetOrCreate(ProductCache.AllProductsKey, () => _repository.GetAll()));
        }

        [HttpGet, Route("{id:int}")]
        public IHttpActionResult GetById(int id)
        {
            var product = _repository.GetById(id);
            return product == null ? (IHttpActionResult)NotFound() : Ok(product);
        }

        [HttpPost, Route("")]
        public IHttpActionResult Create(ProductInput input)
        {
            if (input == null || !ModelState.IsValid) return BadRequest(ModelState);
            var id = _repository.Create(input); _cache.ClearProducts();
            return CreatedAtRoute("DefaultApi", new { controller = "Products", id = id }, _repository.GetById(id));
        }

        [HttpPut, Route("{id:int}")]
        public IHttpActionResult Update(int id, ProductInput input)
        {
            if (input == null || !ModelState.IsValid) return BadRequest(ModelState);
            if (!_repository.Update(id, input)) return NotFound();
            _cache.ClearProducts(); return Ok(_repository.GetById(id));
        }

        [HttpDelete, Route("{id:int}")]
        public IHttpActionResult Delete(int id)
        {
            if (!_repository.Delete(id)) return NotFound();
            _cache.ClearProducts(); return Ok(new { message = "Product deleted." });
        }

        [HttpPost, Route("transfer")]
        public IHttpActionResult Transfer(StockTransferInput input)
        {
            if (input == null || !ModelState.IsValid) return BadRequest(ModelState);
            try { _repository.TransferStock(input.FromProductId, input.ToProductId, input.Quantity); _cache.ClearProducts(); return Ok(new { message = "Stock transferred successfully." }); }
            catch (InvalidOperationException ex) { return BadRequest(ex.Message); }
            catch (ArgumentException ex) { return BadRequest(ex.Message); }
        }
    }

    public class StockTransferInput
    {
        public int FromProductId { get; set; }
        public int ToProductId { get; set; }
        public int Quantity { get; set; }
    }
}