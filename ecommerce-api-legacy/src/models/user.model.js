class UserModel {
  constructor(db) {
    this.db = db;
  }

  findIdByEmail(email) {
    return this.db.get('SELECT id FROM users WHERE email = ?', [email]);
  }

  async create(name, email, passwordHash) {
    const { lastID } = await this.db.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
    return lastID;
  }

  // Usuário, matrículas e pagamentos saem juntos: nada fica órfão.
  removeWithDependents(userId) {
    return this.db.transaction(async () => {
      await this.db.run(
        'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
        [userId],
      );
      await this.db.run('DELETE FROM enrollments WHERE user_id = ?', [userId]);
      const { changes } = await this.db.run('DELETE FROM users WHERE id = ?', [userId]);
      return changes === 1;
    });
  }
}

module.exports = { UserModel };
