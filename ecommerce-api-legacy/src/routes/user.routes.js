const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

function createUserRoutes(controller, requireAdmin) {
  const router = express.Router();
  router.delete('/api/users/:id', requireAdmin, asyncHandler(controller.remove));
  return router;
}

module.exports = { createUserRoutes };
