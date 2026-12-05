class AppError extends Error {
  constructor(message, statusCode = 500) {
    super(message);
    this.statusCode = statusCode;
  }
}
class ValidationError extends AppError { constructor(m) { super(m, 400); } }
class UnauthorizedError extends AppError { constructor(m) { super(m, 401); } }
class ForbiddenError extends AppError { constructor(m) { super(m, 403); } }
class NotFoundError extends AppError { constructor(m) { super(m, 404); } }
class ConflictError extends AppError { constructor(m) { super(m, 409); } }

module.exports = { AppError, ValidationError, UnauthorizedError, ForbiddenError, NotFoundError, ConflictError };
