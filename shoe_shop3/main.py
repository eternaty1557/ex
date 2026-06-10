import os, sys
import shutil
from PyQt6 import uic
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import (
    QMainWindow, QFileDialog, QVBoxLayout,
    QApplication, QMessageBox)
from db import *

BASE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(BASE, "photos")

def photo_path(name):
    if name:
        full = os.path.join(PHOTOS, os.path.basename(name))
        if os.path.exists(full):
            return full
    return os.path.join(PHOTOS, "z.png")

# МИКСИН: карточки товаров
class ProductMixin:
    def setup(self):
        self.sel = None
        self.children = []

        if hasattr(self, "combo_supplier"):
            self.combo_supplier.addItem("Все")
            self.combo_supplier.addItems(get_suppliers())
            self.combo_supplier.currentTextChanged.connect(self.load)
        if hasattr(self, "combo_cat"):
            self.combo_cat.addItem("Все")
            self.combo_cat.addItems(get_categories())
            self.combo_cat.currentTextChanged.connect(self.load)
        if hasattr(self, "combo_manuf"):
            self.combo_manuf.addItem("Все")
            self.combo_manuf.addItems(get_manufacturers())
            self.combo_manuf.currentTextChanged.connect(self.load)
        if hasattr(self, "line"):
            self.line.textChanged.connect(self.load)
        if hasattr(self, "combo_sort"):
            self.combo_sort.addItem("без сортировки")
            self.combo_sort.addItems(["дешевле", "дороже"])
            self.combo_sort.currentTextChanged.connect(self.load)

        self.load()

        layout = self.scrollAreaWidgetContents.layout()
        if layout is None:
            layout = QVBoxLayout()
            self.scrollAreaWidgetContents.addLayout(layout)

    def clear(self):
        layout = self.scrollAreaWidgetContents.layout()
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        return layout

    def load(self):
        search = self.line.text() if hasattr(self, "line") else ""
        manuf = self.combo_manuf.currentText() if hasattr(self, "combo_manuf") else "Все"
        cat = self.combo_cat.currentText() if hasattr(self, "combo_cat") else "Все"
        supplier = self.combo_supplier.currentText() if hasattr(self, "combo_supplier") else "Все"
        sort = False
        if hasattr(self, "combo_sort"):
            sort = self.combo_sort.currentText() == "дороже"
        data = get_products(search, supplier, manuf, cat,  sort)
        layout = self.clear()
        for p in data:
            card = uic.loadUi("ui/card.ui")
            card.lbl_photo.setPixmap(QPixmap(photo_path(p.get("photo", ""))))
            card.lbl_name.setText(f"Name: {p.get("name", "")}")
            card.lbl_article.setText(f"Article: {p.get("article", "")}")
            card.lbl_category.setText(p.get("category", ""))
            card.lbl_manufacturer.setText(p.get("manufacturer", ""))
            card.lbl_supplier.setText(p.get("supplier", ""))
            card.lbl_price.setText(f"Price: {p.get("price", "")}")
            card.lbl_discount.setText(f"Discount: {p.get("discount", "")} %")
            card.lbl_count.setText(f"Остаток: {p.get("count", "")}")
            card.mousePressEvent = lambda e, pid = p["id"]: self.select(pid)
            layout.addWidget(card)
        layout.addStretch()

    def select(self, product_id):
        self.sel = product_id

    def open_child(self, class_window):
        self.children.append(class_window)
        class_window.show()

# АВТОРИЗАЦИЯ
class Auth(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("ui/auth.ui", self)
        self.btn1.clicked.connect(self.login)
        self.btn2.clicked.connect(lambda:self.open(Guest))

    def login(self):
        try:
            user = auth_user(self.line1.text().strip(), self.line2.text().strip())
            role = (user["role"] or "").strip().lower()

            if role == "admin":
                self.open(Admin, user)
            elif role == "user":
                self.open(Client, user)
            elif role == "manager":
                self.open(Manager, user)
        except:
            QMessageBox.warning(self, "not", "right")

    def open(self, class_window, user = None):
        try:
            self.w = class_window(user) if user else class_window()
            self.w.show()
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "", str(e))
    @staticmethod
    def logout(current_window):
        current_window.close()
        w = Auth()
        w.show()

# ГОСТЬ — только просмотр, без фильтров
class Guest(QMainWindow, ProductMixin):
    def __init__(self):
        super().__init__()
        uic.loadUi("ui/simple.ui", self)
        self.lbl_role.setText("Гость")
        self.setup()
        self.out.clicked.connect(lambda: Auth.logout(self))

# КЛИЕНТ — только просмотр, без фильтров
class Client(QMainWindow, ProductMixin):
    def __init__(self, user=None):
        super().__init__()
        uic.loadUi("ui/simple.ui", self)
        if user:
            self.lbl_role.setText(f"добрый день {user['last_name']} {user['first_name']} Покупатель")
        self.setup()

# МЕНЕДЖЕР — просмотр + фильтрация + сортировка + поиск
class Manager(QMainWindow, ProductMixin):
    def __init__(self, user=None):
        super().__init__()
        uic.loadUi("ui/full_view.ui", self)
        if user:
            self.lbl_role.setText(f"{user['last_name']} {user['first_name']} — Менеджер")
        self.btn_add.hide()
        self.btn_edit.hide()
        self.btn_del.hide()
        self.setup()

# ФОРМА ТОВАРА
class ProductForm(QMainWindow):
    def __init__(self, parent_window, product_id = None):
        super().__init__()
        uic.loadUi("ui/product_form.ui", self)
        self.parent_window = parent_window
        self.photo = None
        self.product_id = product_id
        self.btn_save.clicked.connect(self.save)
        self.btn_photo.clicked.connect(self.choose_photo)
        self.btn_cancel.clicked.connect(self.close)

        for s in get_suppliers():
            self.cb_supplier.addItem(s)
        for c in get_categories():
            self.cb_category.addItem(c)
        for m in get_manufacturers():
            self.cb_manufacturer.addItem(m)

        if product_id:
            self.lbl_title.setText("Редактировать")
            self.fill(get_product(product_id))

    def fill(self, p):
        try:
            self.le_article.setText(p.get("article", "")),
            self.le_name.setText(p.get("name", ""))
            self.le_count_ed.setText(p.get("count_ed", ""))
            self.cb_supplier.setCurrentText(p.get("supplier", ""))
            self.cb_manufacturer.setCurrentText(p.get("manufacturer", ""))
            self.cb_category.setCurrentText(p.get("category", ""))
            self.sp_discount.setValue(p.get("discount",""))
            self.sp_count.setValue(p.get("count", ""))
            self.photo = p.get("photo", "")
        except Exception as e:
            QMessageBox.critical(self, "error", str(e))

    def choose_photo(self):
        name,_ = QFileDialog.getOpenFileName(self, "choose", "", "*.png *.jpg *.jpeg")
        if name:
            dest = os.path.join(PHOTOS, os.path.basename(name))
            if not os.path.exists(dest):
                shutil.copy(name, dest)
            self.photo = f"photos/{os.path.basename(name)}"
            self.lbl_photo.setText(os.path.basename(name))

    def save(self):
        try:
            if not self.le_article.text().strip() or not self.le_name.text().strip():
                self.lbl_err.setText("Артикул и название обязательны")
                return
            data = {
                "article": self.le_article.text().strip(),
                "name": self.le_name.text().strip(),
                "count_ed": self.le_count_ed.text().strip() or "шт.",
                "price": self.sp_price.value(),
                "supplier": self.cb_supplier.currentText(),
                "manufacturer": self.cb_manufacturer.currentText(),
                "category": self.cb_category.currentText(),
                "discount": self.sp_discount.value(),
                "count": self.sp_count.value(),
                "description": self.pte_desc.toPlainText(),
                "photo": self.photo,
            }
            if self.product_id:
                update_product(self.product_id, data)
            else:
                add_product(data)
            self.parent_window.load()
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "error", str(e))
# АДМИНИСТРАТОР — полный CRUD товаров
class Admin(QMainWindow, ProductMixin):
    def __init__(self, user=None):
        super().__init__()
        uic.loadUi("ui/full_view.ui", self)
        if user:
            self.lbl_role.setText(f"{user['last_name']} {user['first_name']} {user['sure_name']} — Администратор")
        self.setup()
        self.btn_add.clicked.connect(lambda: self.open_child(ProductForm(self)))
        self.btn_edit.clicked.connect(self.edit)
        self.btn_del.clicked.connect(self.delete)
        self.out.clicked.connect(lambda: Auth.logout(self))

    def edit(self):
        q = QMessageBox.question(self, "редактирование", "Вы точно хотите редактировать этот товар",
                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if q == QMessageBox.StandardButton.Yes:
            try:
                if not self.sel:
                    QMessageBox.warning(self, "Внимание", "Выберите товар")
                    return
                self.open_child(ProductForm(self, self.sel))
            except Exception as e:
                QMessageBox.critical(self, "error", str(e))

    def delete(self):
        if not self.sel:
            QMessageBox.warning(self, "Внимание", "Выберите товар")
            return
        r = QMessageBox.question(self, "Удаление", "Удалить выбранный товар?",
                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if r == QMessageBox.StandardButton.Yes:
            delete_product(self.sel)
            self.sel = None
            self.load()
# ЗАПУСК ПРОГРАММЫ
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("Icon.ico"))
    w = Auth()
    w.show()
    sys.exit(app.exec())
