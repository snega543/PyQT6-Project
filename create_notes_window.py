from PyQt6 import QtCore, QtGui, QtWidgets


class Ui_Form2(object):
    def setupUi(self, Form2):
        Form2.setObjectName("Form2")
        Form2.resize(700, 700)
        Form2.setMinimumSize(QtCore.QSize(700, 700))
        Form2.setMaximumSize(QtCore.QSize(700, 700))
        self.formLayoutWidget = QtWidgets.QWidget(parent=Form2)
        self.formLayoutWidget.setGeometry(QtCore.QRect(10, 0, 681, 691))
        self.formLayoutWidget.setObjectName("formLayoutWidget")
        self.formLayout = QtWidgets.QFormLayout(self.formLayoutWidget)
        self.formLayout.setContentsMargins(0, 0, 0, 0)
        self.formLayout.setObjectName("formLayout")
        self.textNote = QtWidgets.QPlainTextEdit(parent=self.formLayoutWidget)
        self.textNote.setObjectName("textNote")
        self.formLayout.setWidget(2, QtWidgets.QFormLayout.ItemRole.FieldRole, self.textNote)
        self.nameNote = QtWidgets.QLineEdit(parent=self.formLayoutWidget)
        self.nameNote.setObjectName("nameNote")
        self.formLayout.setWidget(0, QtWidgets.QFormLayout.ItemRole.FieldRole, self.nameNote)
        self.tagNote = QtWidgets.QLineEdit(parent=self.formLayoutWidget)
        self.tagNote.setObjectName("tagNote")
        self.formLayout.setWidget(1, QtWidgets.QFormLayout.ItemRole.FieldRole, self.tagNote)
        self.label = QtWidgets.QLabel(parent=self.formLayoutWidget)
        self.label.setObjectName("label")
        self.formLayout.setWidget(0, QtWidgets.QFormLayout.ItemRole.LabelRole, self.label)
        self.label_2 = QtWidgets.QLabel(parent=self.formLayoutWidget)
        self.label_2.setObjectName("label_2")
        self.formLayout.setWidget(1, QtWidgets.QFormLayout.ItemRole.LabelRole, self.label_2)
        self.label_3 = QtWidgets.QLabel(parent=self.formLayoutWidget)
        self.label_3.setObjectName("label_3")
        self.formLayout.setWidget(2, QtWidgets.QFormLayout.ItemRole.LabelRole, self.label_3)
        self.saveButton = QtWidgets.QPushButton(parent=self.formLayoutWidget)
        self.saveButton.setObjectName("saveButton")
        self.formLayout.setWidget(3, QtWidgets.QFormLayout.ItemRole.SpanningRole, self.saveButton)

        self.retranslateUi(Form2)
        QtCore.QMetaObject.connectSlotsByName(Form2)

    def retranslateUi(self, Form2):
        _translate = QtCore.QCoreApplication.translate
        Form2.setWindowTitle(_translate("Form2", "Создание заметки"))
        self.label.setText(_translate("Form2", "Название"))
        self.label_2.setText(_translate("Form2", "Тэг"))
        self.label_3.setText(_translate("Form2", "Содержание"))
        self.saveButton.setText(_translate("Form2", "Сохранить заметку"))
