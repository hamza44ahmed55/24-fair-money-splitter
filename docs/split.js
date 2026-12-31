// The same rules as moneysplit/, in whole piastres, so the page runs without the
// tool. Nothing here divides a pound into a fraction of a piastre: the shares are
// integers and the leftovers are handed out one at a time.

const ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩";
const PERSIAN = "۰۱۲۳۴۵۶۷۸۹";

export function parseAmount(text) {
  let cleaned = String(text ?? "")
    .replace(/[٠-٩]/g, (c) => String(ARABIC_INDIC.indexOf(c)))
    .replace(/[۰-۹]/g, (c) => String(PERSIAN.indexOf(c)))
    .replace(/EGP|LE|ج\.م|جنيه/g, "")
    .replace(/\u066b/g, ".")
    .replace(/,/g, "")
    .trim();
  if (!cleaned) return { ok: false, reasonKey: "empty" };
  const negative = cleaned.startsWith("-");
  if (negative) cleaned = cleaned.slice(1).trim();
  if ((cleaned.match(/\./g) || []).length > 1) return { ok: false, reasonKey: "too_many_points" };
  const [whole, fraction = ""] = cleaned.split(".");
  if (!whole && !fraction) return { ok: false, reasonKey: "not_an_amount", detail: String(text) };
  if ((whole && !/^\d+$/.test(whole)) || (fraction && !/^\d+$/.test(fraction))) {
    return { ok: false, reasonKey: "not_an_amount", detail: String(text) };
  }
  if (fraction.length > 2) return { ok: false, reasonKey: "too_many_places", places: fraction.length };
  const piastres = Number(whole || "0") * 100 + Number((fraction || "0").padEnd(2, "0"));
  return { ok: true, piastres: negative ? -piastres : piastres };
}

export function formatPiastres(piastres) {
  const sign = piastres < 0 ? "-" : "";
  const value = Math.abs(piastres);
  const pounds = Math.floor(value / 100);
  const rest = value % 100;
  return `${sign}${pounds.toLocaleString("en-US")}.${String(rest).padStart(2, "0")}`;
}

export function parsePeople(text) {
  const items = String(text ?? "")
    .split(",")
    .map((part) => part.trim())
    .filter(Boolean);
  if (!items.length) return { ok: false, reasonKey: "no_people" };
  const people = [];
  for (const item of items) {
    const match = item.match(/^(.*?)\s*(?:[x×*=]\s*(\d+))?$/);
    const name = (match[1] || "").trim();
    const weight = match[2] === undefined ? 1 : Number(match[2]);
    if (!name) return { ok: false, reasonKey: "blank_name" };
    if (!Number.isInteger(weight) || weight < 0) return { ok: false, reasonKey: "bad_weight", detail: item };
    people.push({ name, weight });
  }
  const names = people.map((person) => person.name);
  if (new Set(names).size !== names.length) return { ok: false, reasonKey: "same_name" };
  if (people.every((person) => person.weight === 0)) return { ok: false, reasonKey: "all_zero" };
  return { ok: true, people };
}

export function split(total, people) {
  const sign = total < 0 ? -1 : 1;
  const amount = Math.abs(total);
  const pool = people.reduce((sum, person) => sum + person.weight, 0);
  const exact = people.map((person) => (amount * person.weight) / pool);
  const shares = exact.map((value) => Math.floor(value));
  let left = amount - shares.reduce((sum, value) => sum + value, 0);
  const order = people
    .map((person, index) => ({ index, rest: exact[index] - shares[index], name: person.name }))
    .sort((a, b) => (b.rest - a.rest) || a.name.localeCompare(b.name) || a.index - b.index);
  for (const entry of order) {
    if (left <= 0) break;
    shares[entry.index] += 1;
    left -= 1;
  }
  const took = shares.map((value, index) => value > Math.floor(exact[index]));
  return people.map((person, index) => ({
    name: person.name,
    weight: person.weight,
    piastres: sign * shares[index],
    exact: sign * exact[index],
    tookLeftover: took[index],
  }));
}
