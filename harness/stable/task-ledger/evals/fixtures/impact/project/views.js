import { formatAmount } from "./format.js";
export const invoice = total => formatAmount(total);
export const receipt = total => formatAmount(total);
