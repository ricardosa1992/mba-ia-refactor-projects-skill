const { FakePaymentGateway } = require('./payment.gateway.fake');

const GATEWAY_TIMEOUT_MS = 10000;

// Interface: charge(amount, cardNumber) -> { approved }
class HttpPaymentGateway {
  constructor({ apiKey, baseUrl }) {
    Object.assign(this, { apiKey, baseUrl });
  }

  async charge(amount, cardNumber) { // o contrato do provedor real vem da documentação dele
    const response = await fetch(`${this.baseUrl}/charges`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${this.apiKey}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ amount, card: cardNumber }),
      signal: AbortSignal.timeout(GATEWAY_TIMEOUT_MS),
    });
    if (!response.ok) throw new Error(`Gateway respondeu ${response.status}`);
    return { approved: (await response.json()).approved === true };
  }
}

function createPaymentGateway(config, logger) {
  if (config.paymentGatewayKey) {
    if (!config.paymentGatewayUrl) throw new Error('PAYMENT_GATEWAY_URL é obrigatório quando PAYMENT_GATEWAY_KEY está definido');
    return new HttpPaymentGateway({ apiKey: config.paymentGatewayKey, baseUrl: config.paymentGatewayUrl });
  }
  if (config.appEnv === 'production') throw new Error('PAYMENT_GATEWAY_KEY é obrigatório com APP_ENV=production');
  return new FakePaymentGateway(logger);
}

module.exports = { createPaymentGateway };
