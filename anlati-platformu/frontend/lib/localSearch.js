// Hafıza — cihaz içi arama.
// Kullanıcı sorgusu bu dosyadan hiçbir yere gönderilmez: arama, graf verisinden
// tarayıcıda kurulan küçük bir dizin üzerinde yapılır. Üçüncü taraf LLM, uzak
// arama servisi veya web isteği yoktur.

const DISCIPLINE_LABELS = {
  tarih: "Tarih",
  antropoloji: "Antropoloji",
  felsefe: "Felsefe",
  mantik: "Mantık",
  edebiyat: "Edebiyat",
  sosyoloji: "Sosyoloji",
  bilim: "Bilim",
  din: "Din",
};

const STOPWORDS = new Set(["ve", "veya", "ile", "bir", "the", "de", "da", "den", "dan", "için"]);

// Yalnızca keşfi kolaylaştıran yerel eş anlamlı grupları. Bunlar seçilmiş bir
// kaynak metinden değil, arayüz sözlüğünden gelir ve cihazda tutulur.
const SYNONYM_GROUPS = [
  ["savaş", "muharebe", "çatışma", "harp", "sefer"],
  ["bilim", "ilim", "teknik"],
  ["din", "iman", "itikad"],
  ["felsefe", "düşünce"],
  ["mantık", "akıl", "usavurma", "us"],
  ["edebiyat", "yazın"],
  ["tarih", "geçmiş"],
  ["toplum", "sosyal", "sosyoloji"],
  ["kültür", "kultur"],
  ["ispat", "kanıt", "delil"],
  ["paradoks", "çelişki", "çakışma"],
  ["yüzyıl", "asır"],
  ["şehir", "kent"],
  ["olay", "hadise"],
];

const SUFFIXES = [
  "lardan", "lerden", "larından", "lerinden", "ları", "leri", "mış", "miş",
  "muş", "müş", "lar", "ler", "dan", "den", "tan", "ten", "nin", "nın",
  "nun", "nün", "lık", "lik", "lük", "siz", "sız", "suz", "süz", "mak",
  "mek", "cı", "ci", "cu", "cü", "çı", "çi", "çu", "çü", "ya", "ye", "yi",
  "yı", "yu", "yü", "da", "de", "ta", "te", "ın", "in", "un", "ün",
].sort((a, b) => b.length - a.length);

export function normalizeTr(value) {
  return String(value || "")
    .toLocaleLowerCase("tr-TR")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/ı/g, "i")
    .replace(/[^a-z0-9\s-]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function tokenize(value) {
  return normalizeTr(value)
    .split(/[\s-]+/)
    .filter((token) => token && !STOPWORDS.has(token));
}

function stem(word) {
  if (word.length < 5) return word;
  for (const suffix of SUFFIXES) {
    if (word.endsWith(suffix) && word.length - suffix.length >= 3) {
      return word.slice(0, -suffix.length);
    }
  }
  return word;
}

const synonymMap = (() => {
  const map = new Map();
  SYNONYM_GROUPS.forEach((group) => {
    const forms = [...new Set(group.flatMap((word) => [normalizeTr(word), stem(normalizeTr(word))]))];
    forms.forEach((form) => map.set(form, forms));
  });
  return map;
})();

function expandTokens(tokens) {
  const result = new Set(tokens);
  tokens.forEach((token) => {
    const forms = synonymMap.get(token);
    if (forms) forms.forEach((form) => result.add(form));
    const rooted = stem(token);
    result.add(rooted);
    const rootForms = synonymMap.get(rooted);
    if (rootForms) rootForms.forEach((form) => result.add(form));
  });
  return [...result];
}

export function yearValueOf(node) {
  const match = String((node && node.time_span && node.time_span.begin) || "").match(/(-?\d{1,4})/);
  if (!match) return Number.POSITIVE_INFINITY;
  const value = Number(match[1]);
  return /MÖ/i.test(String(node.time_span.begin)) ? -value : value;
}

export function buildLocalIndex(nodes = []) {
  return nodes.map((node) => {
    const title = String(node.title || "");
    const year = String((node.time_span && node.time_span.begin) || "");
    const discipline = node.discipline || "tarih";
    const titleTokens = tokenize(title);
    const slugTokens = tokenize(String(node.id || "").replace(/-/g, " "));
    return {
      id: node.id,
      node,
      title,
      titleNorm: normalizeTr(title),
      discipline,
      disciplineLabel: DISCIPLINE_LABELS[discipline] || discipline,
      year,
      yearValue: yearValueOf(node),
      tokens: [...new Set([...titleTokens, ...slugTokens])],
      expanded: expandTokens([...titleTokens, ...slugTokens, normalizeTr(discipline), normalizeTr(DISCIPLINE_LABELS[discipline] || "")]),
    };
  });
}

function withinOneEdit(a, b) {
  if (Math.abs(a.length - b.length) > 1 || a === b) return false;
  let i = 0;
  let j = 0;
  let edits = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) {
      i += 1;
      j += 1;
      continue;
    }
    edits += 1;
    if (edits > 1) return false;
    if (a.length > b.length) i += 1;
    else if (a.length < b.length) j += 1;
    else {
      i += 1;
      j += 1;
    }
  }
  return true;
}

/**
 * Sorguyu yerel dizinde puanlar. Dönen her sonuç `reason` alanında eşleşmenin
 * nedenini taşır; arayüz bunu "neden eşleşti" olarak gösterir.
 */
export function searchLocal(index = [], query = "", { limit = 0 } = {}) {
  const text = String(query || "").trim();
  if (!text) {
    return index.map((entry) => ({ ...entry, score: 0, reason: "Tüm kayıtlar" }));
  }
  const phrase = normalizeTr(text);
  const rawTokens = tokenize(text);
  if (!rawTokens.length) return [];
  const queryTokens = expandTokens(rawTokens);

  const results = [];
  index.forEach((entry) => {
    let score = 0;
    const reasons = new Set();
    if (entry.titleNorm === phrase) {
      score += 120;
      reasons.add("Başlık tam eşleşmesi");
    } else if (entry.titleNorm.startsWith(phrase)) {
      score += 90;
      reasons.add("Başlık başlangıcı");
    } else if (entry.titleNorm.includes(phrase)) {
      score += 45;
      reasons.add("Başlık içinde");
    }

    queryTokens.forEach((token) => {
      if (entry.titleNorm === token) score += 60;
      else if (entry.tokens.includes(token)) {
        score += rawTokens.includes(token) ? 45 : 28;
        reasons.add("Başlık sözcüğü");
      } else if (entry.expanded.includes(token)) {
        score += 22;
        reasons.add("Eş anlamlı / kök");
      } else if (token.length >= 4 && entry.tokens.some((candidate) => withinOneEdit(candidate, token))) {
        score += 10;
        reasons.add("Yakın yazım");
      }
    });

    if (score > 0) {
      results.push({ ...entry, score, reason: [...reasons].slice(0, 2).join(" · ") || "Sözcük eşleşmesi" });
    }
  });

  results.sort((a, b) => b.score - a.score || a.yearValue - b.yearValue || a.title.localeCompare(b.title, "tr"));
  return limit > 0 ? results.slice(0, limit) : results;
}
