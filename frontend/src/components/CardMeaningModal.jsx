import { useEffect, useState } from "react";
import { getCardDetails } from "../api/tarot.js";
import { orientationLabel } from "../utils/cardOrientation.js";
import Modal from "./Modal.jsx";

function MeaningSection({ title, meaning, drawn }) {
  return (
    <section className={`meaning-section ${drawn ? "meaning-drawn" : ""}`}>
      <h4>
        {title} {drawn && <span>本次抽到</span>}
      </h4>
      <p>{meaning.meaning}</p>
      {meaning.keywords.length > 0 && (
        <ul className="meaning-keywords" aria-label={`${title}關鍵字`}>
          {meaning.keywords.map((keyword) => (
            <li key={keyword}>{keyword}</li>
          ))}
        </ul>
      )}
      <dl>
        <dt>感情</dt>
        <dd>{meaning.love}</dd>
        <dt>工作</dt>
        <dd>{meaning.career}</dd>
        <dt>反思</dt>
        <dd>{meaning.reflection}</dd>
      </dl>
    </section>
  );
}

export default function CardMeaningModal({ card, onClose }) {
  const [details, setDetails] = useState(null);
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    getCardDetails(card.id, controller.signal).then(
      (result) => {
        if (!controller.signal.aborted) setDetails(result);
      },
      (failure) => {
        if (!controller.signal.aborted) setError(failure.message);
      },
    );
    return () => controller.abort();
  }, [card.id, attempt]);

  return (
    <Modal
      titleId="cardMeaningTitle"
      descriptionId="cardMeaningSubtitle"
      className="meaning-modal"
      onClose={onClose}
    >
      <h3 id="cardMeaningTitle">{card.zh}的牌義</h3>
      <p className="sheet-sub" id="cardMeaningSubtitle">
        {card.en} · 本次抽到{orientationLabel(card.reversed)}
      </p>
      {error ? (
        <div className="meaning-status">
          <p role="alert">{error}</p>
          <button
            className="btn-gold"
            onClick={() => {
              setError("");
              setAttempt((value) => value + 1);
            }}
          >
            重試載入牌義
          </button>
        </div>
      ) : details ? (
        <div className="meaning-content">
          <section className="meaning-symbolism">
            <h4>牌面象徵</h4>
            <p>{details.symbolism}</p>
          </section>
          <div className="meaning-directions">
            <MeaningSection
              title="正位"
              meaning={details.upright}
              drawn={!card.reversed}
            />
            <MeaningSection
              title="逆位"
              meaning={details.reversed}
              drawn={card.reversed}
            />
          </div>
        </div>
      ) : (
        <p className="meaning-status" role="status">
          正在載入牌義⋯
        </p>
      )}
    </Modal>
  );
}
