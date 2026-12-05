const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

function createCheckoutRoutes(controller) {
  const router = express.Router();
  router.post('/api/checkout', asyncHandler(controller.checkout));
  return router;
}

module.exports = { createCheckoutRoutes };
