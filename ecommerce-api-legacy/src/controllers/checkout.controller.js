const {
  requireObject, requireFields, parseInteger, requireString, parseEmail, parseDigits, optionalString,
} = require('../validators');

// Campos do body (contrato): usr, eml, pwd, c_id, card.
const REQUIRED_FIELDS = ['usr', 'eml', 'c_id', 'card'];

class CheckoutController {
  constructor({ checkout }) {
    this.checkoutService = checkout;
  }

  checkout = async (req, res) => {
    const body = requireObject(req.body);
    requireFields(body, REQUIRED_FIELDS);

    const result = await this.checkoutService.checkout({
      name: requireString(body.usr, 'usr'),
      email: parseEmail(body.eml, 'eml'),
      password: optionalString(body.pwd, 'pwd'),
      courseId: parseInteger(body.c_id, 'c_id', { min: 1 }),
      cardNumber: parseDigits(body.card, 'card'),
    });

    res.status(200).json({ msg: 'Sucesso', enrollment_id: result.enrollmentId });
  };
}

module.exports = { CheckoutController };
