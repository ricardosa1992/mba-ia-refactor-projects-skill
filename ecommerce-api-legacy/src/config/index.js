const path = require('path');

const ROOT_DIR = path.resolve(__dirname, '..', '..'); // raiz do projeto

// Única leitura do ambiente. Padrões não secretos repetem o original (porta 3000, banco em memória).
function loadConfig(env = process.env) {
  const warnings = []; // o config não tem logger: o entry point registra os avisos

  const dbPath = env.DB_PATH || ':memory:';
  const adminToken = env.ADMIN_TOKEN || null;
  if (!adminToken) {
    warnings.push('ADMIN_TOKEN ausente: rotas administrativas recusam todas as chamadas');
  }

  return Object.freeze({
    appEnv: env.APP_ENV || 'development', // 'production' recusa o gateway fake
    host: env.HOST || null, // ausente: todas as interfaces, como o app.listen(porta) original
    port: Number(env.PORT || 3000),
    dbPath: dbPath === ':memory:' ? dbPath : path.resolve(ROOT_DIR, dbPath),
    adminToken,
    paymentGatewayKey: env.PAYMENT_GATEWAY_KEY || null, // ausente: gateway de desenvolvimento
    paymentGatewayUrl: env.PAYMENT_GATEWAY_URL || null,
    seedPassword: env.SEED_PASSWORD || null, // ausente: senha aleatória para o usuário do seed
    logLevel: env.LOG_LEVEL || 'info',
    warnings,
  });
}

module.exports = { loadConfig };
