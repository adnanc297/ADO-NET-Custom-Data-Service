using System;
using System.Linq;
using System.Runtime.Caching;

namespace AdoNetDataService.Services
{
    public class ProductCache
    {
        private static readonly MemoryCache Cache = MemoryCache.Default;
        private readonly int _seconds;
        private const string AllKey = "products:all";

        public ProductCache(int seconds) { _seconds = Math.Max(1, seconds); }

        public T GetOrCreate<T>(string key, Func<T> factory)
        {
            var value = Cache.Get(key);
            if (value != null) return (T)value;
            var created = factory();
            if (created != null)
                Cache.Set(key, created, DateTimeOffset.UtcNow.AddSeconds(_seconds));
            return created;
        }

        public void ClearProducts()
        {
            foreach (var key in Cache.Select(x => x.Key)
                .Where(k => k.StartsWith("products:", StringComparison.Ordinal)).ToArray())
                Cache.Remove(key);
        }

        public static string AllProductsKey { get { return AllKey; } }
    }
}