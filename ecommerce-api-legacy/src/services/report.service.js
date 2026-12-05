const { PAYMENT_STATUS } = require('../models/payment.model');

class ReportService {
  constructor({ courses, enrollments }) {
    Object.assign(this, { courses, enrollments });
  }

  // Duas queries no total, qualquer que seja o número de cursos e matrículas.
  financialReport = async () => {
    const courses = await this.courses.listWithRevenue(PAYMENT_STATUS.PAID);
    const students = await this.enrollments.listStudentsWithPayment();

    const byCourse = new Map(courses.map((c) => [c.id, []]));
    students.forEach(({ courseId, student, paid }) => byCourse.get(courseId)?.push({ student, paid }));

    return courses.map((c) => ({ course: c.title, revenue: c.revenue, students: byCourse.get(c.id) }));
  };
}

module.exports = { ReportService };
