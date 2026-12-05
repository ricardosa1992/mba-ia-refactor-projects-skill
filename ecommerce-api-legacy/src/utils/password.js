const crypto = require('crypto');
const { promisify } = require('util');

const scrypt = promisify(crypto.scrypt);
const KEY_LENGTH = 64;
const SALT_BYTES = 16;
const RANDOM_PASSWORD_BYTES = 18;

async function hashPassword(password) {
  const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
  const key = await scrypt(String(password), salt, KEY_LENGTH);
  return `scrypt$${salt}$${key.toString('hex')}`;
}

async function verifyPassword(password, stored) {
  const [scheme, salt, hex] = String(stored).split('$');
  if (scheme !== 'scrypt' || !salt || !hex) return false;
  const expected = Buffer.from(hex, 'hex');
  const actual = await scrypt(String(password), salt, expected.length);
  return crypto.timingSafeEqual(actual, expected);
}

// Substitui a senha padrão fixa quando o cliente não envia uma.
const randomPassword = () => crypto.randomBytes(RANDOM_PASSWORD_BYTES).toString('base64url');

module.exports = { hashPassword, verifyPassword, randomPassword };
