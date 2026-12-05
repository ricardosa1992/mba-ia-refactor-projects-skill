const COURSE_ACTIVE = 1;

class CourseModel {
  constructor(db) {
    this.db = db;
  }

  findActiveById(courseId) {
    return this.db.get('SELECT id, title, price FROM courses WHERE id = ? AND active = ?', [courseId, COURSE_ACTIVE]);
  }

  // Receita somada no banco; cursos sem pagamento aparecem com 0.
  listWithRevenue(paidStatus) {
    return this.db.all(
      `SELECT c.id, c.title, COALESCE(SUM(CASE WHEN p.status = ? THEN p.amount ELSE 0 END), 0) AS revenue
         FROM courses c
         LEFT JOIN enrollments e ON e.course_id = c.id
         LEFT JOIN payments p ON p.id = (SELECT MIN(id) FROM payments WHERE enrollment_id = e.id)
        GROUP BY c.id, c.title
        ORDER BY c.id`,
      [paidStatus],
    );
  }
}

module.exports = { CourseModel };
