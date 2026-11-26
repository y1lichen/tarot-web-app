import { useRef } from "react";
import Modal from "./Modal.jsx";
import { GUIDE_STEPS, STEP_GUIDES } from "../data/stepGuides.js";
import "../styles/guide.css";

export default function StepGuide({ step, onClose }) {
  const primary = useRef(null);
  const guide = STEP_GUIDES[step];
  const index = GUIDE_STEPS.indexOf(step);
  return (
    <Modal
      className="step-guide"
      titleId="guide-title"
      descriptionId="guide-description"
      initialFocusRef={primary}
      onClose={onClose}
    >
      <div className="guide-orbit" aria-hidden="true">
        <span className="guide-orbit-ring" />
        <span className="guide-orbit-star">✧</span>
        <span className="guide-orbit-number">
          {String(index + 1).padStart(2, "0")}
        </span>
      </div>
      <p className="guide-eyebrow">{guide.label}</p>
      <h3 id="guide-title">{guide.title}</h3>
      <p className="guide-description" id="guide-description">
        每一步，都是與自己對話的一小段旅程。
      </p>
      <div className="guide-section">
        <span className="guide-section-label">這一步怎麼做</span>
        <h4>{guide.action}</h4>
        <p>{guide.instructions}</p>
      </div>
      <div className="guide-section guide-meaning">
        <span className="guide-section-label">在塔羅中的用途</span>
        <p>{guide.purpose}</p>
      </div>
      <p className="guide-tip">
        <span aria-hidden="true">✦</span>
        {guide.tip}
      </p>
      <button
        ref={primary}
        className="btn-gold guide-continue"
        onClick={onClose}
      >
        {guide.button}
        <span aria-hidden="true"> ↗</span>
      </button>
      <div className="guide-footer">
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
        <span>隨時點選「步驟說明」再次查看</span>
      </div>
    </Modal>
  );
}
