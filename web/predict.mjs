export function predict(description, model) {
  if (!model) return null;
  // Only this title pattern overlaps the compact vocabulary.
  const text = description
    .toLowerCase()
    .replace(/\bmachine learning engineers?\b/g, " ");
  const counts = new Map();
  for (const word of text.match(/[\p{L}\p{N}_]{2,}/gu) ?? []) {
    if (Object.hasOwn(model.terms, word))
      counts.set(word, (counts.get(word) ?? 0) + 1);
  }
  let squared = 0;
  let weighted = 0;
  const matches = [];
  for (const [word, count] of counts) {
    const [idf, coefficient] = model.terms[word];
    const value = count * idf;
    squared += value ** 2;
    weighted += value * coefficient;
    if (coefficient !== 0) matches.push(word);
  }
  if (!matches.length) return null;
  const margin = model.bias + weighted / Math.sqrt(squared);
  return { role: model.roles[margin > 0 ? 1 : 0], margin, matches };
}
