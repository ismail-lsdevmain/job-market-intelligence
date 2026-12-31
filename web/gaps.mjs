export function gaps(skills, selected) {
  let total = 0;
  let covered = 0;
  const missing = [];
  for (const [name, count] of Object.entries(skills)) {
    total += count;
    if (selected.has(name)) covered += count;
    else if (count > 0) missing.push([name, count]);
  }
  missing.sort(([a, x], [b, y]) => y - x || a.localeCompare(b));
  return {
    covered,
    total,
    percent: total ? Math.round((100 * covered) / total) : 0,
    missing,
  };
}
