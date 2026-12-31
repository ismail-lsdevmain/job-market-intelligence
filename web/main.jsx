import SkillGaps from "./SkillGaps.jsx";
import RolePreview from "./RolePreview.jsx";
import { overlap } from "./overlap.mjs";
import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import data from "./report.json";
import "./style.css";

const {
  scores,
  leader,
  matrix_order: roles,
  logistic_terms,
  employers,
  excluded,
} = data.evaluation;
const names = {
  majority: "Majority",
  naive_bayes: "Naive Bayes",
  logistic: "Logistic regression",
};
const percent = (x) => (100 * x).toFixed(1) + "%";

function Comparison() {
  const [model, select] = useState(leader);
  const score = scores[model];
  return (
    <section>
      <h2>Role predictions</h2>
      <p>
        {data.listings - excluded} listings · {employers} employer groups · 3
        folds
      </p>
      <label>
        Classifier{" "}
        <select value={model} onChange={(event) => select(event.target.value)}>
          {Object.keys(scores).map((key) => (
            <option key={key} value={key}>
              {names[key]}
            </option>
          ))}
        </select>
      </label>
      <div aria-live="polite">
        <h3>
          {percent(score.accuracy)} accuracy · {score.macro_f1.toFixed(3)} macro
          F1
        </h3>
        <table>
          <caption>Rows show title labels. Columns show predictions.</caption>
          <thead>
            <tr>
              <th scope="col">Role</th>
              {roles.map((role) => (
                <th key={role} scope="col">
                  {role}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {roles.map((role, i) => (
              <tr key={role}>
                <th scope="row">{role}</th>
                {score.confusion[i].map((n, j) => (
                  <td key={j} className={i === j ? "correct" : ""}>
                    {n}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        Highest macro F1 on these folds — {names[leader]}. Labels come from
        titles and may be wrong.
      </p>
    </section>
  );
}
function Skills() {
  const [selected, setSelected] = useState("");
  const [search, setSearch] = useState("");
  const { total, rows } = overlap(data, selected, search);
  return (
    <section>
      <h2>Skill mentions</h2>
      <p>Explore skills listed together in the same description.</p>
      <label>
        Listings with
        <select
          value={selected}
          onChange={(e) => {
            setSelected(e.target.value);
            setSearch("");
          }}
        >
          <option value="">All listings</option>
          {Object.keys(data.skills).map((skill) => (
            <option key={skill}>{skill}</option>
          ))}
        </select>
      </label>
      <label>
        Find a skill
        <input
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </label>
      <p role="status">
        {total} listings{selected && " mentioning " + selected} · {rows.length}{" "}
        {selected ? "other skills" : "skills"}
      </p>
      {!rows.length && <p>No matching skills. Try a different filter.</p>}
      {rows.map(({ name, count, share }) => (
        <div className="bar" key={name}>
          <span>{name}</span>
          <meter aria-label={name} min="0" max="1" value={share} />
          <b>{count}</b>
          <span>{percent(share)}</span>
        </div>
      ))}
    </section>
  );
}
function Dashboard() {
  return (
    <main>
      <header>
        <strong>◩　Job Market Intelligence</strong>
        <time>{data.date} UTC</time>
      </header>
      <h1>Remote data roles</h1>
      <p>Himalayas searches · {data.queries.join(" / ")}</p>
      <div className="grid">
        <Skills />
        <Comparison />
      </div>
      <SkillGaps roles={data.roleSkills} />
      <RolePreview model={data.browser} />
      <section>
        <h2>What influenced logistic regression?</h2>
        <p>
          Largest positive term weights after refitting on all eligible
          descriptions. Common words can reflect writing style or language.
        </p>
        {roles.map((role) => (
          <p key={role}>
            <strong>{role}</strong>　{logistic_terms[role].join(" · ")}
          </p>
        ))}
      </section>
    </main>
  );
}
createRoot(document.getElementById("root")).render(<Dashboard />);
