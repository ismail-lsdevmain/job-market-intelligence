export function overlap(report, selected = "", search = "") {
  const total = selected ? report.skills[selected] : report.listings;
  const counts = selected
    ? report.pairs.flatMap(([a, b, count]) => {
        if (selected === a) return [[b, count]];
        if (selected === b) return [[a, count]];
        return [];
      })
    : Object.entries(report.skills);
  const query = search.trim().toLowerCase();
  const rows = counts
    .filter(([name]) => name.toLowerCase().includes(query))
    .sort(([a, x], [b, y]) => y - x || a.localeCompare(b))
    .map(([name, count]) => ({
      name,
      count,
      share: total ? count / total : 0,
    }));
  return { total, rows };
}
