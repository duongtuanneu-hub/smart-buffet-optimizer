const whole = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 0 });
const decimal = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 1 });

/** Ticket prices are known to the đồng. */
export const price = (amount: number) => `${whole.format(amount)}đ`;

/** Estimates are shown to a thousand đồng: finer digits would pretend to a precision we lack. */
export const estimate = (amount: number) => price(Math.round(amount / 1000) * 1000);

export const signed = (amount: number) =>
  `${amount >= 0 ? "+" : "−"}${estimate(Math.abs(amount))}`;

export const grams = (amount: number) => `${whole.format(amount)} g`;
export const percent = (amount: number) => `${decimal.format(Math.abs(amount))}%`;

export const day = (iso: string) => iso.split("-").reverse().join("/");

/** "1.250.000" or "1250000" typed by hand. Null when it is not a whole positive number. */
export function parsePrice(text: string): number | null {
  const digits = text.replace(/[\s.đ]/gi, "");
  return /^\d{1,10}$/.test(digits) && Number(digits) > 0 ? Number(digits) : null;
}

/** "62,5" or "62.5", and "1.250" as the app itself writes 1250. Null when not a positive number. */
export function parseNumber(text: string): number | null {
  const typed = text.trim();
  const thousands = /^[1-9]\d{0,2}(\.\d{3})+$/.test(typed);
  const plain = thousands ? typed.replaceAll(".", "") : typed.replace(",", ".");
  return /^\d+(\.\d+)?$/.test(plain) && Number(plain) > 0 ? Number(plain) : null;
}

/** For search: "ghe" finds "Ghẹ". */
export const fold = (text: string) =>
  text
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/đ/gi, "d")
    .toLowerCase();

/** The same rule the API uses to call two names equal. */
export const nameKey = (text: string) => text.normalize("NFC").trim().replace(/\s+/g, " ").toLowerCase();
