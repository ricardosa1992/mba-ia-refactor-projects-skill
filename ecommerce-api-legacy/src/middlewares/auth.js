const crypto = require('crypto');
const { ForbiddenError, UnauthorizedError } = require('../errors');

// Token administrativo lido do ambiente (ADMIN_TOKEN), enviado em Authorization: Bearer <token>.
function requireAdmin(adminToken) {
  return (req, res, next) => {
    const [scheme, token] = (req.get('Authorization') || '').split(' ');
    if (!token || scheme.toLowerCase() !== 'bearer') return next(new UnauthorizedError('Autenticação obrigatória'));
    if (!adminToken) return next(new ForbiddenError('Acesso administrativo não configurado')); // fail closed
    const given = Buffer.from(token);
    const expected = Buffer.from(adminToken);
    if (given.length !== expected.length || !crypto.timingSafeEqual(given, expected)) {
      return next(new ForbiddenError('Token inválido'));
    }
    return next();
  };
}

module.exports = { requireAdmin };
