// The page's copy of the rules, checked with the same examples and the same
// properties as the Python tests, so the two cannot drift apart quietly.
import { parseAmount, formatPiastres, parsePeople, split } from "../docs/split.js";
import assert from "assert";

let passed = 0;
function check(name, body) {
  try {
    body();
    passed += 1;
  } catch (error) {
    console.error(`FAIL ${name}`);
    console.error(`  ${error.message}`);
    process.exitCode = 1;
  }
}

check("amounts are read in piastres", () => {
  assert.equal(parseAmount("100").piastres, 10000);
  assert.equal(parseAmount("1,250.50").piastres, 125050);
  assert.equal(parseAmount("١٢٥٠٫٥٠").piastres, 125050);
  assert.equal(parseAmount("-100.50").piastres, -10050);
});

check("three decimal places are refused, not rounded", () => {
  assert.equal(parseAmount("1.234").reasonKey, "too_many_places");
});

check("money is written to two places", () => {
  assert.equal(formatPiastres(10000), "100.00");
  assert.equal(formatPiastres(7), "0.07");
  assert.equal(formatPiastres(125050), "1,250.50");
});

check("people are read with their weights", () => {
  assert.deepEqual(parsePeople("Ali, Sara x2, Mona").people, [
    { name: "Ali", weight: 1 },
    { name: "Sara", weight: 2 },
    { name: "Mona", weight: 1 },
  ]);
});

check("the same name twice is refused", () => {
  assert.equal(parsePeople("Ali, Ali").reasonKey, "same_name");
});

check("a hundred pounds three ways leaves nothing behind", () => {
  const people = parsePeople("Ali, Sara, Mona").people;
  const shares = split(10000, people);
  assert.deepEqual(shares.map((s) => s.piastres), [3334, 3333, 3333]);
  assert.equal(shares.reduce((sum, s) => sum + s.piastres, 0), 10000);
});

check("two shares pays twice", () => {
  const people = parsePeople("Ali, Sara x2, Mona").people;
  const shares = split(10000, people);
  assert.deepEqual(shares.map((s) => s.piastres), [2500, 5000, 2500]);
});

check("a property: a thousand random bills always add back", () => {
  let seed = 20261231;
  const next = () => {
    seed = (seed * 1103515245 + 12345) % 2147483648;
    return seed;
  };
  for (let round = 0; round < 1000; round += 1) {
    const total = next() % 1000000;
    const size = 1 + (next() % 12);
    const people = [];
    for (let index = 0; index < size; index += 1) people.push({ name: `Person ${index}`, weight: 1 + (next() % 3) });
    const shares = split(total, people);
    assert.equal(shares.reduce((sum, s) => sum + s.piastres, 0), total, `round ${round}`);
    for (const share of shares) assert.ok(Math.abs(share.piastres - share.exact) < 1, `round ${round}: ${share.name}`);
  }
});

check("a property: the order of the list changes nobody's answer", () => {
  const people = parsePeople("Ali, Sara x2, Mona, Hoda").people;
  const forward = split(10000, people);
  const backward = split(10000, [...people].reverse());
  const byName = (shares) => Object.fromEntries(shares.map((s) => [s.name, s.piastres]));
  assert.deepEqual(byName(forward), byName(backward));
});

check("a property: a refund is the bill upside down", () => {
  const people = parsePeople("Ali, Sara, Mona").people;
  const forward = split(10000, people).map((s) => s.piastres);
  const backward = split(-10000, people).map((s) => s.piastres);
  assert.deepEqual(forward, backward.map((value) => -value));
});

console.log(`browser engine: ${passed} checks passed`);
