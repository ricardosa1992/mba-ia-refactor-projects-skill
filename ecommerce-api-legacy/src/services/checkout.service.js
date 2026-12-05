const { NotFoundError, ValidationError } = require('../errors');
const { PAYMENT_STATUS } = require('../models/payment.model');
const { hashPassword, randomPassword } = require('../utils/password');
const { maskCard } = require('../utils/mask');

class CheckoutService {
  constructor({ db, users, courses, enrollments, payments, auditLogs, gateway, logger }) {
    Object.assign(this, { db, users, courses, enrollments, payments, auditLogs, gateway, logger });
  }

  checkout = async ({ name, email, password, courseId, cardNumber }) => {
    const course = await this.courses.findActiveById(courseId);
    if (!course) throw new NotFoundError('Curso não encontrado');

    const { approved } = await this.gateway.charge(course.price, cardNumber);
    this.logger.info(`Cobrança do curso ${course.id} no cartão ${maskCard(cardNumber)}: ${approved ? 'aprovada' : 'recusada'}`);
    if (!approved) throw new ValidationError('Pagamento recusado');

    // Usuário, matrícula, pagamento e auditoria: tudo ou nada.
    const enrollmentId = await this.db.transaction(async () => {
      const existing = await this.users.findIdByEmail(email);
      const userId = existing
        ? existing.id
        : await this.users.create(name, email, await hashPassword(password ?? randomPassword()));
      const newEnrollmentId = await this.enrollments.create(userId, course.id);
      await this.payments.create(newEnrollmentId, course.price, PAYMENT_STATUS.PAID);
      await this.auditLogs.record(`Checkout curso ${course.id} por ${userId}`);
      return newEnrollmentId;
    });

    return { enrollmentId };
  };
}

module.exports = { CheckoutService };
