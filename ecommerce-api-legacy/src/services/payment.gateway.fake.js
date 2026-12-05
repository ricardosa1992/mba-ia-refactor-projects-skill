// Gateway de desenvolvimento: reproduz a regra do original para a linha de base continuar comparável.
// Nunca é usado com APP_ENV=production (ver createPaymentGateway).
const APPROVED_PREFIX = '4';

class FakePaymentGateway {
  constructor(logger) {
    logger.warn('PAYMENT_GATEWAY_KEY ausente: gateway de pagamento FAKE ativo, nenhuma cobrança é real');
  }

  async charge(amount, cardNumber) {
    return { approved: String(cardNumber).startsWith(APPROVED_PREFIX) };
  }
}

module.exports = { FakePaymentGateway };
