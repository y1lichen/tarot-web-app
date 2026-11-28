import { useEffect, useRef } from "react";
import { GUIDE_STEPS, STEP_GUIDES } from "../data/stepGuides.js";
import "../styles/guide.css";

export default function StepGuide({ step, inert = false }) {
  const panel = useRef(null);
  useEffect(() => {
    panel.current.scrollTop = 0;
  }, [step]);
  const guide = STEP_GUIDES[step];
  const index = GUIDE_STEPS.indexOf(step);
  return (
    <aside
      ref={panel}
      className="step-guide"
      aria-labelledby="guide-title"
      tabIndex={0}
      inert={inert}
    >
      <header className="guide-heading">
        <span className="guide-number" aria-hidden="true">
          {String(index + 1).padStart(2, "0")}
        </span>
        <div>
          <p className="guide-eyebrow">{guide.label}</p>
          <h2 id="guide-title">{guide.title}</h2>
        </div>
        <span className="guide-star" aria-hidden="true">
          ✧
        </span>
      </header>
      <div
        className="guide-progress"
        aria-label={`引導 ${index + 1} / ${GUIDE_STEPS.length}`}
      >
        {GUIDE_STEPS.map((s, i) => (
          <span
            key={s}
            className={i === index ? "active" : i < index ? "complete" : ""}
          />
        ))}
      </div>
      <section className="guide-section" aria-labelledby="guide-action">
        <p className="guide-section-label">這一步怎麼做</p>
        <h3 id="guide-action">{guide.action}</h3>
        <p>{guide.instructions}</p>
      </section>
      <section
        className="guide-section guide-meaning"
        aria-labelledby="guide-purpose"
      >
        <h3 id="guide-purpose" className="guide-section-label">
          在塔羅中的用途
        </h3>
        <p>{guide.purpose}</p>
      </section>
      {guide.orientation && (
        <section
          className="guide-section guide-meaning"
          aria-labelledby="guide-orientation"
        >
          <h3 id="guide-orientation" className="guide-section-label">
            認識正位與逆位
          </h3>
          <dl className="guide-orientations">
            {guide.orientation.map((item) => (
              <div key={item.name}>
                <dt>{item.name}</dt>
                <dd>{item.explanation}</dd>
              </div>
            ))}
          </dl>
          <p>
            正逆位會在解讀完成時揭曉。閱讀時，請把牌義、所在位置與自己的處境一起看。
          </p>
        </section>
      )}
      <p className="guide-tip">
        <span aria-hidden="true">✦</span>
        {guide.tip}
      </p>
    </aside>
  );
}
