// Express 4 não repassa Promises rejeitadas: este wrapper leva o erro ao errorHandler.
module.exports = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
