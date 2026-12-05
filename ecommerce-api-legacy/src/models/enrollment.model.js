const UNKNOWN_STUDENT = 'Unknown';

class EnrollmentModel {
  constructor(db) {
    this.db = db;
  }

  async create(userId, courseId) {
    const { lastID } = await this.db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
    return lastID;
  }

  // Uma query para todos os alunos de todos os cursos (substitui as 2 queries por matrícula).
  async listStudentsWithPayment() {
    const rows = await this.db.all(
      `SELECT e.course_id, u.name AS student, p.amount AS paid
         FROM enrollments e
         LEFT JOIN users u ON u.id = e.user_id
         LEFT JOIN payments p ON p.id = (SELECT MIN(id) FROM payments WHERE enrollment_id = e.id)
        ORDER BY e.course_id, e.id`,
    );
    return rows.map((row) => ({
      courseId: row.course_id,
      student: row.student ?? UNKNOWN_STUDENT,
      paid: row.paid ?? 0,
    }));
  }
}

module.exports = { EnrollmentModel };
