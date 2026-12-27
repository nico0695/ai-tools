export async function shippingCost({ logisticsUrl }, { zipCode, weightGrams }) {
  const query = new URLSearchParams({ zipCode, weightGrams });
  const response = await fetch(`${logisticsUrl}/quotes?${query}`);
  if (!response.ok) {
    throw new Error(`Shipping quote failed with status ${response.status}`);
  }
  const quote = await response.json();
  return quote.cents;
}
