import { formatPiastres, parseAmount, parsePeople, split } from "./split.js";

const state = { lang: location.hash === "#en" ? "en" : "ar" };

const words = {
  ar: {
    title: "تقسيم الفلوس",
    subtitle: "قسّم أي مبلغ على أي عدد من الناس، من غير ما يضيع قرش ولا يطلع قرش من الهوا.",
    langButton: "EN",
    tryHeading: "جرّب فاتورة",
    amountLabel: "المبلغ (جنيه)",
    peopleLabel: "الناس، وكل واحد كام نصيب (Ali, Sara x2, Mona)",
    thName: "الاسم",
    thWeight: "الأنصبة",
    thShare: "المبلغ",
    total: "الإجمالي",
    ruleHeading: "القاعدة",
    ruleRows: [
      ["كل واحد ياخد الجزء الصحيح", "بنحسب نصيبه بالظبط، وبعدين بناخد الجزء الصحيح بس: مفيش كسور في القروش."],
      ["الباقي بيتوزع قرش قرش", "القروش اللي فضلت بتتدي واحد واحد للي فاضل لهم أكبر كسر، مش بتضيع ولا بتتحسب مرتين."],
      ["التعادل بيتحل بالاسم", "لو اتنين ليهم نفس الكسر، اللي اسمه أولا بياخد القرش، فالزيادة ما بتروحش لحد عشوائي."],
    ],
    notesHeading: "ليه الاختبارات هنا مش أمثلة",
    notes: [
      ["القرش مش كسر.", "الجنيه 100 قرش، وكل حساب هنا بأعداد صحيحة. الكسور العشرية في الكمبيوتر مش دقيقة، و0.1 + 0.2 مش 0.3، فمبلغ بيقرب من النص بيطلع قرش ناقص أو زيادة."],
      ["مثال مش اختبار.", "المثال بيقول: 100 جنيه على 3 = 33.34 و33.33 و33.33. الاختبار اللي بيفرق بيقول: أي مبلغ، وأي عدد من الناس، الأنصبة بترجع للمبلغ بالظبط، ومحدش بعيد عن نصيبه أكتر من قرش. الأول بيتجرب مرة، والتاني بيتجرب على ألف فاتورة عشوائية."],
      ["الترتيب مش بيفرق.", "لو غيّرت ترتيب الأسماء، كل واحد بياخد نفس المبلغ بالظبط، لأن التعادل بيتحل بالاسم. فيه اختبار بيخلط القائمة ويتأكد."],
      ["والفلوس السالبة بتنقسم.", "لو المبلغ مرتجع (بالسالب)، الأنصبة بتكون نفس الفاتورة بالمقلوب بالظبط، ومحدش بياخد مبلغ سالب من فاتورة موجبة."],
    ],
    problems: {
      empty: "المبلغ فاضي.",
      too_many_points: "المبلغ فيه أكتر من علامة عشرية.",
      not_an_amount: "ده مش مبلغ.",
      too_many_places: (places) => `المبلغ فيه ${places} أرقام بعد العلامة؛ الفلوس بتتكتب برقمين، والأداة مش هتقرّب قرش حد.`,
      no_people: "مفيش حد يقسم معاه.",
      blank_name: "فيه اسم فاضي.",
      bad_weight: (detail) => `الأنصبة لازم تكون أعداد صحيحة: ${detail}`,
      same_name: "فيه اسم متكرر، والقسمة هتبقى غامضة.",
      all_zero: "كل الأنصبة صفر، مفيش طريقة عادلة.",
    },
    leftover: "خد القرش الزيادة",
  },
  en: {
    title: "Fair money splitter",
    subtitle: "Split any amount between any number of people, with no piastre lost and none invented.",
    langButton: "العربية",
    tryHeading: "Try a bill",
    amountLabel: "Amount (pounds)",
    peopleLabel: "People, and how many shares each (Ali, Sara x2, Mona)",
    thName: "Name",
    thWeight: "Shares",
    thShare: "Amount",
    total: "Total",
    ruleHeading: "The rule",
    ruleRows: [
      ["Everyone takes their floor", "Each exact share is worked out, then only the whole piastres are given out: no fractions of a piastre."],
      ["The rest goes a piastre at a time", "What is left is handed out one piastre each to the largest remainders, so nothing is lost and nothing is counted twice."],
      ["A tie is broken by name", "When two remainders are equal, the name that comes first takes the piastre, so the extra never goes to somebody at random."],
    ],
    notesHeading: "Why the tests here are properties, not examples",
    notes: [
      ["A piastre is not a fraction.", "A pound is 100 piastres and every sum here is a whole number. Binary floating point is not exact, and 0.1 + 0.2 is not 0.3, which is how a bill comes out a piastre short or a piastre over."],
      ["An example is not a test.", "An example says: 100 pounds three ways is 33.34, 33.33, 33.33. The test that earns its keep says: whatever the amount and however many people, the shares add back to the amount and nobody is more than a piastre from their exact share. The first is tried once; the second is tried on a thousand random bills."],
      ["The order does not matter.", "Reorder the names and every person still gets exactly the same amount, because ties are broken by name. A test shuffles the list and checks it."],
      ["A refund splits too.", "For a negative amount the shares are the bill upside down exactly, and nobody takes a negative share of a positive bill."],
    ],
    problems: {
      empty: "The amount is empty.",
      too_many_points: "The amount has more than one decimal point.",
      not_an_amount: "That is not an amount.",
      too_many_places: (places) => `The amount has ${places} decimal places; money is written to two, and this will not round somebody's piastre away.`,
      no_people: "There is nobody to split between.",
      blank_name: "One of the names is empty.",
      bad_weight: (detail) => `Shares are whole numbers: ${detail}`,
      same_name: "Two people have the same name, so the answer would be ambiguous.",
      all_zero: "Every weight is zero, so there is no fair way to divide this.",
    },
    leftover: "took the extra piastre",
  },
};

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function problemText(t, problem) {
  const entry = t.problems[problem.reasonKey];
  if (typeof entry === "function") return entry(problem.places ?? problem.detail);
  return entry || "";
}

function render() {
  const t = words[state.lang];
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.title = `${t.title} · ${state.lang === "ar" ? "Fair money splitter" : "قسّام الفلوس"}`;
  document.getElementById("title").textContent = t.title;
  document.getElementById("subtitle").textContent = t.subtitle;
  document.getElementById("lang").textContent = t.langButton;
  document.getElementById("try-heading").textContent = t.tryHeading;
  document.getElementById("amount-label").textContent = t.amountLabel;
  document.getElementById("people-label").textContent = t.peopleLabel;
  document.getElementById("th-name").textContent = t.thName;
  document.getElementById("th-weight").textContent = t.thWeight;
  document.getElementById("th-share").textContent = t.thShare;
  document.getElementById("rule-heading").textContent = t.ruleHeading;
  document.getElementById("notes-heading").textContent = t.notesHeading;

  const ruleRows = document.getElementById("rule-rows");
  ruleRows.textContent = "";
  for (const [head, body] of t.ruleRows) {
    const row = el("tr");
    row.append(el("td", "", head), el("td", "", body));
    ruleRows.append(row);
  }

  const notes = document.getElementById("notes");
  notes.textContent = "";
  for (const [head, body] of t.notes) {
    const item = el("li");
    item.append(el("b", "", head), document.createTextNode(` ${body}`));
    notes.append(item);
  }

  show();
}

function show() {
  const t = words[state.lang];
  const problem = document.getElementById("problem");
  const rows = document.getElementById("rows");
  rows.textContent = "";
  problem.textContent = "";

  const amount = parseAmount(document.getElementById("amount").value);
  if (!amount.ok) {
    problem.textContent = problemText(t, amount);
    return;
  }
  const people = parsePeople(document.getElementById("people").value);
  if (!people.ok) {
    problem.textContent = problemText(t, people);
    return;
  }

  const shares = split(amount.piastres, people.people);
  for (const share of shares) {
    const row = el("tr");
    const name = el("td", "", share.name);
    if (share.tookLeftover) name.append(el("span", "who", t.leftover));
    row.append(name, el("td", "num", String(share.weight)), el("td", "num", formatPiastres(share.piastres)));
    rows.append(row);
  }

  const total = el("tr", "total");
  total.append(el("td", "", t.total), el("td", "", ""), el("td", "num", formatPiastres(shares.reduce((sum, share) => sum + share.piastres, 0))));
  rows.append(total);
}

document.getElementById("lang").addEventListener("click", () => {
  state.lang = state.lang === "ar" ? "en" : "ar";
  history.replaceState(null, "", state.lang === "en" ? "#en" : "#");
  render();
  document.getElementById("lang").focus();
});

document.getElementById("amount").addEventListener("input", show);
document.getElementById("people").addEventListener("input", show);

const params = new URLSearchParams(location.search);
if (params.get("amount")) document.getElementById("amount").value = params.get("amount");
if (params.get("people")) document.getElementById("people").value = params.get("people");

render();
