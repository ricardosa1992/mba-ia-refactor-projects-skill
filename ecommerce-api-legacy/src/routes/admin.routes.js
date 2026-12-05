const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

function createAdminRoutes(controller, requireAdmin) {
  const router = express.Router();
  router.use('/api/admin', requireAdmin); // só o prefixo /api/admin: o router é montado na raiz
  router.get('/api/admin/financial-report', asyncHandler(controller.financialReport));
  return router;
}

module.exports = { createAdminRoutes };
