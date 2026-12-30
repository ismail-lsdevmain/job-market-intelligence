import React, { useState } from "react";
import { predict } from "./predict.mjs";

export default function RolePreview({ model }) {
  const [text, setText] = useState("");
  const result = predict(text, model);
  return (
    <section>
      <h2>Try a role prediction</h2>
      <p>
        This separate two-role model compares analyst and scientist work. Text
        stays in this tab.
      </p>
      {model ? (
        <>
          <label htmlFor="duties">Job responsibilities</label>
          <textarea
            id="duties"
            rows="3"
            maxLength={5000}
            spellCheck={false}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Build SQL dashboards and weekly reports"
          />
          <div role="status">
            {result ? (
              <>
                <strong>{result.role}</strong> · Matched words:{" "}
                {result.matches.join(", ")}
              </>
            ) : text.trim() ? (
              "No weighted words found. Add specific tasks or tools."
            ) : (
              "Enter a description to see the closest role."
            )}
          </div>
        </>
      ) : (
        <p>Too few examples to train both roles.</p>
      )}
    </section>
  );
}
