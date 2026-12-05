// Formato de erro do original: texto puro com o status.
const sendError = (res, status, message) => res.status(status).type('text/plain').send(message);

module.exports = { sendError };
