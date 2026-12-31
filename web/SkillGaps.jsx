import React, { useState } from "react";
import { gaps } from "./gaps.mjs";

export default function SkillGaps({ roles }) {
  const [selected, setSelected] = useState(new Set());
  const names = new Set(
    Object.values(roles).flatMap((role) => Object.keys(role.skills)),
  );
  function toggle(name) {
    const next = new Set(selected);
    if (next.has(name)) next.delete(name);
    else next.add(name);
    setSelected(next);
  }
  return (
    <section className="gaps">
      <h2>Compare your skills</h2>
      <p>
        Select skills you use. Coverage measures your share of tracked skill
        mentions in this sample. It cannot predict hiring chances.
      </p>
      <div role="group" aria-label="Your skills">
        {[...names].sort().map((name) => (
          <button
            key={name}
            aria-pressed={selected.has(name)}
            onClick={() => toggle(name)}
          >
            {name}
          </button>
        ))}
        <button
          disabled={!selected.size}
          onClick={() => setSelected(new Set())}
        >
          Clear selection
        </button>
      </div>
      <div className="grid" aria-live="polite">
        {Object.entries(roles).map(([role, { skills, listings }]) => {
          const { covered, total, percent, missing } = gaps(skills, selected);
          return (
            <div key={role}>
              <h3>
                {role} · {listings} listings
              </h3>
              {total === 0 ? (
                <p>No tracked skills found.</p>
              ) : (
                <>
                  <strong>
                    {percent}% coverage · {covered} of {total} mentions
                  </strong>
                  {missing.length ? (
                    <>
                      <p>Most frequent skills outside your selection</p>
                      <ol>
                        {missing.slice(0, 3).map(([name, count]) => (
                          <li key={name}>
                            {name} · {count} of {listings} listings
                          </li>
                        ))}
                      </ol>
                    </>
                  ) : (
                    <p>All tracked skills selected for this role.</p>
                  )}
                </>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
