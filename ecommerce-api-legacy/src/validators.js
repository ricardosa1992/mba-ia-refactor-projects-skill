const { ValidationError } = require('./errors');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const DIGITS_PATTERN = /^\d+$/;

function requireObject(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new ValidationError('Bad Request');
  return body;
}

function isBlank(value) {
  return value === undefined || value === null || value === '';
}

function requireFields(source, fields, message = 'Bad Request') {
  if (fields.some((field) => isBlank(source[field]))) throw new ValidationError(message);
}

function parseInteger(value, field, { min } = {}) {
  const number = Number(value);
  if (isBlank(value) || typeof value === 'boolean' || !Number.isInteger(number)) {
    throw new ValidationError(`${field} deve ser um número inteiro`);
  }
  if (min !== undefined && number < min) throw new ValidationError(`${field} deve ser maior ou igual a ${min}`);
  return number;
}

function requireString(value, field) {
  if (typeof value !== 'string' || value.trim() === '') throw new ValidationError(`${field} deve ser um texto`);
  return value.trim();
}

function parseEmail(value, field) {
  const email = requireString(value, field);
  if (!EMAIL_PATTERN.test(email)) throw new ValidationError(`${field} deve ser um email válido`);
  return email;
}

function parseDigits(value, field) {
  if (typeof value !== 'string' || !DIGITS_PATTERN.test(value)) {
    throw new ValidationError(`${field} deve ser um texto só com dígitos`);
  }
  return value;
}

function optionalString(value, field) {
  if (isBlank(value)) return null;
  if (typeof value !== 'string') throw new ValidationError(`${field} deve ser um texto`);
  return value;
}

module.exports = { requireObject, requireFields, parseInteger, requireString, parseEmail, parseDigits, optionalString };
