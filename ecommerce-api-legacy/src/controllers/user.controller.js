const { parseInteger } = require('../validators');

class UserController {
  constructor({ users }) {
    this.users = users;
  }

  // Status 200 e corpo em texto, como o original; matrículas e pagamentos agora saem junto com o usuário.
  remove = async (req, res) => {
    const userId = parseInteger(req.params.id, 'id', { min: 1 });
    await this.users.removeWithDependents(userId);
    res.status(200).send('Usuário deletado, junto com as matrículas e pagamentos.');
  };
}

module.exports = { UserController };
