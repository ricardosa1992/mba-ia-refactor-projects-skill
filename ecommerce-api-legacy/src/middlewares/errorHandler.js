// Registrado depois de todas as rotas, no composition root.
function errorHandler(logger, sendError) {
  // Quatro parâmetros: é assim que o Express reconhece um handler de erro.
  return (err, req, res, next) => {
    if (res.headersSent) return next(err);
    if (err.type === 'entity.parse.failed') return sendError(res, 400, 'JSON inválido');
    const status = err.statusCode || err.status || 500;
    if (status >= 500) logger.error(err);
    return sendError(res, status, status >= 500 ? 'Erro interno' : err.message);
  };
}

module.exports = { errorHandler };
