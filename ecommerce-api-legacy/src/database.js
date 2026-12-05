const sqlite3 = require('sqlite3');
const { hashPassword, randomPassword } = require('./utils/password');

// Conexão única com interface de Promises. Banco em memória: abrir de novo seria outro banco vazio,
// por isso o composition root abre uma vez e injeta.
function openDatabase(filename) {
  const raw = new sqlite3.Database(filename);
  let queue = Promise.resolve(); // serializa transações na conexão única

  const db = {
    run: (sql, params = []) => new Promise((resolve, reject) => {
      raw.run(sql, params, function onRun(err) { // function: lastID e changes vêm de this
        if (err) reject(err); else resolve({ lastID: this.lastID, changes: this.changes });
      });
    }),
    get: (sql, params = []) => new Promise((resolve, reject) => {
      raw.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
    }),
    all: (sql, params = []) => new Promise((resolve, reject) => {
      raw.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
    }),
    exec: (sql) => new Promise((resolve, reject) => {
      raw.exec(sql, (err) => (err ? reject(err) : resolve()));
    }),
    // Tudo ou nada. Transações concorrentes entram numa fila para não colidirem na mesma conexão.
    transaction: (work) => {
      const run = async () => {
        await db.run('BEGIN');
        try {
          const result = await work();
          await db.run('COMMIT');
          return result;
        } catch (err) {
          await db.run('ROLLBACK');
          throw err;
        }
      };
      const result = queue.then(run, run);
      queue = result.catch(() => {});
      return result;
    },
  };
  return db;
}

const SCHEMA = `
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT);
CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER);
CREATE TABLE IF NOT EXISTS enrollments (
  id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
  course_id INTEGER REFERENCES courses(id)
);
CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY,
  enrollment_id INTEGER REFERENCES enrollments(id) ON DELETE CASCADE,
  amount REAL,
  status TEXT
);
CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME);
`;

function initSchema(db) {
  return db.exec(SCHEMA);
}

// Mesmos dados do seed original; roda só com o banco vazio, para não duplicar num banco em arquivo.
async function seed(db, { seedPassword, logger }) {
  const { total } = await db.get('SELECT COUNT(*) AS total FROM users');
  if (total > 0) return;

  let password = seedPassword;
  if (!password) {
    password = randomPassword();
    logger.warn('SEED_PASSWORD ausente: usuário do seed criado com senha aleatória');
  }
  const passwordHash = await hashPassword(password);

  await db.transaction(async () => {
    await db.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', ['Leonan', 'leonan@fullcycle.com.br', passwordHash]);
    await db.run('INSERT INTO courses (title, price, active) VALUES (?, ?, ?), (?, ?, ?)', ['Clean Architecture', 997.0, 1, 'Docker', 497.0, 1]);
    await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [1, 1]);
    await db.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [1, 997.0, 'PAID']);
  });
}

module.exports = { openDatabase, initSchema, seed };
