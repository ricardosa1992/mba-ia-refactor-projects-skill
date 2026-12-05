// Único arquivo que chama console.
const LEVELS = { error: 0, warn: 1, info: 2, debug: 3 };

function createLogger(level = 'info') {
  const max = LEVELS[level] ?? LEVELS.info;
  const write = (name, out) => (...args) => {
    if (LEVELS[name] <= max) out(new Date().toISOString(), name.toUpperCase(), ...args);
  };
  return {
    error: write('error', console.error),
    warn: write('warn', console.warn),
    info: write('info', console.log),
    debug: write('debug', console.log),
  };
}

module.exports = { createLogger };
