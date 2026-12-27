function normalize(text) {
  return text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
}

export function searchProducts(products, query) {
  const text = normalize(query.trim());
  return products.filter((product) => normalize(product.name).includes(text));
}
