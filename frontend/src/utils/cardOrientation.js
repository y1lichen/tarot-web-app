export function orientationLabel(reversed) {
  if (reversed === true) return "逆位";
  if (reversed === false) return "正位";
  return "正逆位待揭曉";
}

// Use the backend result for display and storage without changing the selected
// cards used by useReading, which would otherwise trigger another request.
export function applyReadingOrientations(cards, reading) {
  if (!reading) return cards;
  const orientations = new Map(
    reading.cards.map((item) => [item.card.id, item.reversed]),
  );
  return cards.map((card) => ({
    ...card,
    reversed: orientations.get(card.id) ?? card.reversed,
  }));
}
