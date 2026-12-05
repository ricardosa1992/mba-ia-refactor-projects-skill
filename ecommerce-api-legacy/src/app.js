// Composition root e entry point (npm start = node src/app.js).
const express = require('express');
const { loadConfig } = require('./config');
const { createLogger } = require('./config/logger');
const { openDatabase, initSchema, seed } = require('./database');
const { UserModel } = require('./models/user.model');
const { CourseModel } = require('./models/course.model');
const { EnrollmentModel } = require('./models/enrollment.model');
const { PaymentModel } = require('./models/payment.model');
const { AuditLogModel } = require('./models/auditLog.model');
const { createPaymentGateway } = require('./services/payment.gateway');
const { CheckoutService } = require('./services/checkout.service');
const { ReportService } = require('./services/report.service');
const { CheckoutController } = require('./controllers/checkout.controller');
const { AdminController } = require('./controllers/admin.controller');
const { UserController } = require('./controllers/user.controller');
const { createCheckoutRoutes } = require('./routes/checkout.routes');
const { createAdminRoutes } = require('./routes/admin.routes');
const { createUserRoutes } = require('./routes/user.routes');
const { requireAdmin } = require('./middlewares/auth');
const { errorHandler } = require('./middlewares/errorHandler');
const { sendError } = require('./middlewares/sendError');

async function createApp(config, logger) {
  const db = openDatabase(config.dbPath); // uma conexão, criada aqui e injetada
  await initSchema(db);
  await seed(db, { seedPassword: config.seedPassword, logger });

  const users = new UserModel(db);
  const courses = new CourseModel(db);
  const enrollments = new EnrollmentModel(db);
  const payments = new PaymentModel(db);
  const auditLogs = new AuditLogModel(db);
  const gateway = createPaymentGateway(config, logger); // implementação escolhida pelo config

  const checkout = new CheckoutService({ db, users, courses, enrollments, payments, auditLogs, gateway, logger });
  const reports = new ReportService({ courses, enrollments });
  const adminOnly = requireAdmin(config.adminToken);

  const app = express();
  app.use(express.json());
  app.use(createCheckoutRoutes(new CheckoutController({ checkout })));
  app.use(createAdminRoutes(new AdminController({ reports }), adminOnly));
  app.use(createUserRoutes(new UserController({ users }), adminOnly));
  app.use(errorHandler(logger, sendError)); // sempre por último
  return app;
}

if (require.main === module) {
  const config = loadConfig();
  const logger = createLogger(config.logLevel);
  config.warnings.forEach((w) => logger.warn(w));
  createApp(config, logger)
    .then((app) => {
      const onListen = () => logger.info(`Frankenstein LMS rodando na porta ${config.port}...`);
      if (config.host) app.listen(config.port, config.host, onListen);
      else app.listen(config.port, onListen);
    })
    .catch((err) => {
      logger.error(err);
      process.exit(1);
    });
}

module.exports = { createApp };
