class AdminController {
  constructor({ reports }) {
    this.reports = reports;
  }

  financialReport = async (req, res) => {
    res.status(200).json(await this.reports.financialReport());
  };
}

module.exports = { AdminController };
