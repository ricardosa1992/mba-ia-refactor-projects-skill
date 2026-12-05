const VISIBLE_CARD_DIGITS = 4;

const maskCard = (cardNumber) => `****${String(cardNumber).slice(-VISIBLE_CARD_DIGITS)}`;

module.exports = { maskCard };
