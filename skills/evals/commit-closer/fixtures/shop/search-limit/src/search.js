const MAX_RESULTS = 20;

export function searchProducts(products, query) {
  const text = query.trim().toLowerCase();
  return products.filter((product) => product.name.toLowerCase().includes(text)).slice(0, MAX_RESULTS);
}
