from PyQt6.QtWidgets import QApplication, QWidget, QPushButton, QTableWidgetItem, QMainWindow
from main_window import Ui_Form as mainWindowUi
from edit_notes_window import Ui_Form1 as editNotesWindow
from create_notes_window import Ui_Form2 as createNotesWindow
from import_notes import Ui_Form as importNotesWindow
import sys
import sqlite3
import csv
import os


# окно импорта заметок
class ImportNotesWindow(QWidget):
    def __init__(self, db, main_window):
        super().__init__()

        self.db = db
        self.main_window = main_window

        self.ui = importNotesWindow()
        self.ui.setupUi(self)
        self.ui.importButton.clicked.connect(self.import_notes)
    
    # функция занесения заметок в БД из файла export_notes_keys.csv
    def import_notes(self):
        input_import = self.ui.importLine.text()

        if os.path.exists(input_import) and ".csv" in input_import:
            cursor = self.db.cursor()

            with open(input_import, "r") as file:
                csv_reader = csv.reader(file)

                for row in csv_reader:
                    tag_in_db_sql =  f"SELECT id FROM tags WHERE name='{row[2]}';"
                    tag_in_db = cursor.execute(tag_in_db_sql).fetchone()

                    if len(tag_in_db) > 0:
                        id_tag = tag_in_db[0]
                    else:
                        add_tag_sql = f"INSERT INTO tags(name) VALUES ('{row[2]}');"
                        cursor.execute(add_tag_sql)
                        self.db.commit()
                        id_tag = cursor.elastrowid
                    
                    add_note_sql = f"INSERT INTO notes(name, notes_text, id_tag) VALUES ('{row[1]}', '{row[3]}', {id_tag})"

                    cursor.execute(add_note_sql)
                    self.db.commit()
            
            cursor.close()

            self.main_window.data = self.main_window.get_data()
            self.main_window.draw_table()

            self.destroy()


# окно редактирования/просмотра заметки
class EditNotes(QWidget):
    def __init__(self, id_notes, db, main_window):
        super().__init__()

        self.id_notes = id_notes
        self.db = db
        self.main_window = main_window
        self.cursor = self.db.cursor()
        self.ui = editNotesWindow()
        self.ui.setupUi(self)

        self.get_notes_edit()

        self.ui.saveButton.clicked.connect(self.save_edit_note)
    
    # функция получения заметки из БД
    def get_notes_edit(self):
        result = self.cursor.execute(
            f"SELECT notes.name, notes.notes_text, tags.name, notes.id_tag FROM notes, tags WHERE notes.id_tag=tags.id AND notes.id={self.id_notes};"
            ).fetchone()
        
        self.id_tag = result[3]

        self.ui.nameNoteEdit.setText(result[0])
        self.ui.tagNoteEdit.setText(result[2])
        self.ui.textNoteEdit.setPlainText(result[1])
    
    # функция сохранения отредактированной заметки в БД
    def save_edit_note(self):
        name = self.ui.nameNoteEdit.text()
        tag = self.ui.tagNoteEdit.text()
        text_note = self.ui.textNoteEdit.toPlainText()

        self.cursor.execute(f"UPDATE notes SET name='{name}', notes_text='{text_note}' WHERE id={self.id_notes};")
        self.db.commit()

        self.cursor.execute(f"UPDATE tags SET name='{tag}' WHERE id={self.id_tag};")
        self.db.commit()

        self.cursor.close()

        self.main_window.data = self.main_window.get_data()
        self.main_window.draw_table()
        
        self.destroy()


# окно создания заметок
class CreateNotes(QWidget):
    def __init__(self, db, main_window):
        super().__init__()

        self.db = db
        self.main_window = main_window
        
        self.cursor = self.db.cursor()

        self.ui = createNotesWindow()
        self.ui.setupUi(self)

        self.ui.saveButton.clicked.connect(self.save_note)
    
    # функция сохранения заметки в БД
    def save_note(self):
        name_note = self.ui.nameNote.text()
        tag_note = self.ui.tagNote.text()
        text_note = self.ui.textNote.toPlainText()

        tag_in_db = self.cursor.execute(f"SELECT id FROM tags WHERE name='#{tag_note}';").fetchall()

        if len(tag_in_db) == 0:
            self.cursor.execute(f"INSERT INTO tags(name) VALUES ('#{tag_note}');")
            self.db.commit()
            id_tag = self.cursor.lastrowid
        else:
            id_tag = tag_in_db[0][0]

        self.cursor.execute(f"INSERT INTO notes(name, notes_text, id_tag) VALUES ('{name_note}', '{text_note}', {id_tag});")
        self.db.commit()
        self.cursor.close()

        self.main_window.data = self.main_window.get_data()
        self.main_window.draw_table()

        self.destroy()


# Главное окно приложения
class ManagerNotes(QMainWindow):
    def __init__(self):
        super().__init__()

        # Подгрузка стиля главного окна
        self.ui = mainWindowUi()
        self.ui.setupUi(self)

        # подключение БД
        self.db = sqlite3.connect("manager_notes_db.db")
        
        # Получение заметок с БД
        self.data = self.get_data()

        # Отрисовка заметок на окне в виде таблицы
        self.draw_table()

        # Привязка кнопки найти к функции поиска
        self.ui.searchButton.clicked.connect(self.search)

        # подвязка кнопки "Создать заметку" к функции вызова окна создания заметки
        self.ui.createButton.clicked.connect(self.open_create_notes_window)

        # привязка кнопки "Удалить" к функции удаления выделенныз заметок
        self.ui.deleteButton.clicked.connect(self.delete_notes)

        # привязка кнопки "Экспорт" к функции экспорта выделенных заметок 
        self.ui.exportButton.clicked.connect(self.export_notes)

        # привязка кнопки "Импорт" к функции открытия окна импорта заметок
        self.ui.importButton.clicked.connect(self.import_notes_window) 
    
    # Функция поиска заметок по тэгу
    def search(self):
        search_input = self.ui.searchInput.text()
        result = []

        if search_input != "":
            for row in range(self.ui.notesList.rowCount()):
                if self.ui.notesList.item(row, 2).text() == f"#{search_input}":
                    r = [
                        self.ui.notesList.item(row, 0).text(),
                        self.ui.notesList.item(row, 1).text(),
                        self.ui.notesList.item(row, 2).text()
                    ]
                    result.append(r)
            
            if len(result) > 0:
                self.ui.notesList.clear()
                self.ui.notesList.setColumnCount(4)
                self.ui.notesList.setRowCount(len(result))
                self.ui.notesList.setHorizontalHeaderLabels(["#", "Название", "Тэг", ""])

                for row in range(len(result)):
                    open_button = QPushButton("Открыть")
                    for col in range(len(result[row])):
                        self.ui.notesList.setItem(row, col, QTableWidgetItem(str(result[row][col])))
                    open_button.clicked.connect(self.open_edit_notes_window)
                    self.ui.notesList.setCellWidget(row, 3, open_button)
        else:
            self.draw_table()

    # функция получения заметок из БД
    def get_data(self):
        cursor = self.db.cursor()
        query = cursor.execute("SELECT notes.id, notes.name, tags.name FROM notes, tags WHERE notes.id_tag=tags.id;")
        result = query.fetchall()
        cursor.close()

        return result

    # функция отрисовки заметок
    def draw_table(self):
        self.ui.notesList.clear()
        self.ui.notesList.setColumnCount(4)
        self.ui.notesList.setRowCount(len(self.data))
        self.ui.notesList.setHorizontalHeaderLabels(["#", "Название", "Тэг", ""])
        for row in range(len(self.data)):
            self.open_button = QPushButton("Открыть")
            for col in range(len(self.data[row])):
                self.ui.notesList.setItem(row, col, QTableWidgetItem(str(self.data[row][col])))
            self.open_button.clicked.connect(self.open_edit_notes_window)
            self.ui.notesList.setCellWidget(row, 3, self.open_button)
    
    # функция открывания окна редактирования заметок
    def open_edit_notes_window(self):
        id_notes = self.ui.notesList.item(self.ui.notesList.currentRow(), 0).text()

        self.en = EditNotes(id_notes=id_notes, db=self.db, main_window=self)
        self.en.show()
    
    # функция открывания окна создания заметок
    def open_create_notes_window(self):
        self.cn = CreateNotes(db=self.db, main_window=self)
        self.cn.show()
    
    # функция удаления выделенных заметок
    def delete_notes(self):
        notes_selected = self.ui.notesList.selectedItems()
        delete_notes_id = []
        row_delete_id = []

        cursor = self.db.cursor()

        for i in range(0, len(notes_selected), 3):
            delete_notes_id.append(notes_selected[i].text())
        
        for row in range(self.ui.notesList.rowCount()):
            if self.ui.notesList.item(row, 0).text() in delete_notes_id:
                row_delete_id.append(row)

        for note in delete_notes_id:
            cursor.execute(f"DELETE FROM notes WHERE id={note}")
            self.db.commit()

        self.data = self.get_data()
        self.draw_table()

        cursor.close()
    
    # функция экспорта выделенных заметок 
    def export_notes(self):
        notes_selected = self.ui.notesList.selectedItems()

        id_notes = []
        dir_is_create = os.listdir()

        for i in range(0, len(notes_selected), 3):
            id_notes.append(notes_selected[i].text())
        
        if len(id_notes) > 0:
            cursor = self.db.cursor()

            if "export" not in dir_is_create:
                os.makedirs("export")
            
            with open("export/export_notes_keys.csv", mode="w") as file:
                writer = csv.writer(file)

                for id_note in id_notes:
                    sql = f"SELECT notes.id, notes.name, tags.name, notes.notes_text FROM notes, tags WHERE notes.id_tag=tags.id AND notes.id={id_note}"
                    note_query = list(cursor.execute(sql).fetchone())
                    writer.writerow(note_query)
            
            for id_note in id_notes:
                sql = f"SELECT notes.id, notes.name, tags.name, notes.notes_text FROM notes, tags WHERE notes.id_tag=tags.id AND notes.id={id_note}"
                result = cursor.execute(sql).fetchone()

                text = (
                    f"id: {result[0]}\n",
                    f"Название: {result[1]}\n",
                    f"Тэг: {result[2]}\n",
                    ("-" * 50) + "\n",
                    f"{result[3]}"
                )

                with open(f"export/{result[1]}.txt", "w") as file:
                    for t in text:
                        file.writelines(t)
        
            cursor.close()
    
    # функция открытия окна импорта заметок
    def import_notes_window(self):
        self.inm = ImportNotesWindow(db=self.db, main_window=self)
        self.inm.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    mn = ManagerNotes()
    mn.show()

    sys.exit(app.exec())
