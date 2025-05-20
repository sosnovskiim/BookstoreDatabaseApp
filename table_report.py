from PyQt6.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery
from PyQt6.QtWidgets import QDialog

from ui.dialog_table_report import Ui_dialog_table_report


class TableReportDialog(QDialog, Ui_dialog_table_report):
    database: QSqlDatabase
    query_report: str

    def __init__(self, database: QSqlDatabase, query_report: str):
        super().__init__()
        self.setupUi(self)
        self.database = database
        self.query_report = query_report
        self.__fill_table_view()

    def __fill_table_view(self):
        model = QSqlTableModel(None, self.database)
        query = QSqlQuery(self.database)
        query.exec(self.query_report)
        model.setQuery(query)
        model.select()
        self.table_view_report.setModel(model)
