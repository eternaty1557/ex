import pymysql
# класс коннекта с бд
class DB:
    def __init__(self):
        self.conn = pymysql.connect(
            host="localhost",
            user="root",
            password="root",
            database="zxc",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )

    def one(self, sql, params=None):
        with self.conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchone()

    def all(self, sql, params=None):
        with self.conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()

    def exec(self, sql, params=None):
        with self.conn.cursor() as cursor:
            cursor.execute(sql, params or ())

db = DB()
# авторизация
def auth_user(login, password):
    return db.one("""select u.id, u.first_name, u.last_name, u.sure_name, r.role 
    from users u
    join role r on u.role_id = r.id
    where login = %s and password = %s""", (login, password))
# получение списка поставщиков
def get_suppliers():
    rows = db.all("SELECT supplier FROM supplier ORDER BY supplier")
    return [r["supplier"] for r in rows]
# получение списка производителей
def get_manufacturers():
    rows = db.all("SELECT manufacturer FROM manufacturer ORDER BY manufacturer")
    return [r["manufacturer"] for r in rows]
#получение списка категорий
def get_categories():
    rows = db.all("SELECT category FROM category ORDER BY category")
    return [r["category"] for r in rows]
# поиск сортировка и фильтрация
def get_products(search="", supplier="Все", manufacturer="Все",
                 category="Все", sort = False):
    sql = (
        """select p.id, p.name, p.article, p.count_ed, p.price, p.discount, p.description, p.photo, p.count,
         m.manufacturer, s.supplier, c.category
         from product p
         join manufacturer m on p.manufacturer = m.id
         join category c on p.category = c.id
         join supplier s on p.supplier = s.id
         where 1=1""")
    params = []
    if search:
        like = f"%{search}%"
        sql += " AND (p.name LIKE %s OR p.article LIKE %s)"
        params += [like, like]
    if supplier != "Все":
        sql += " AND s.supplier = %s"
        params.append(supplier)
    if manufacturer != "Все":
        sql += " AND m.manufacturer = %s"
        params.append(manufacturer)
    if category != "Все":
        sql += " AND c.category = %s"
        params.append(category)

    sql += " order by price desc, id asc" if sort else " order by price asc, id asc"
    return db.all(sql, params)
#получение списка продуктов
def get_product(product_id):
    return db.one(
        "SELECT p.id, p.article, p.name, p.count_ed, p.price, "
        "p.discount, p.count, p.description, p.photo, "
        "s.supplier, m.manufacturer, c.category "
        "FROM product p "
        "JOIN supplier s ON p.supplier = s.id "
        "JOIN manufacturer m ON p.manufacturer = m.id "
        "JOIN category c ON p.category = c.id "
        "WHERE p.id = %s",
        (product_id,))

def get_or_create(table, col, val):
   row = db.one(f"select id from {table} where {col} = %s", (val,))
   if row:
       return row["id"]
   db.exec(f"insert into {table} {col} values(%s)", (val,))
   return db.one(f"select id from {table} where {col} = %s", (val,))["id"]
# добавление продукта
def add_product(data):
    sid = get_or_create("supplier", "supplier", data["supplier"])
    mid = get_or_create("manufacturer", "manufacturer", data["manufacturer"])
    cid = get_or_create("category", "category", data["category"])
    db.exec(
        "INSERT INTO product(article, name, count_ed, price, supplier, manufacturer, "
        "category, discount, count, description, photo) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (data["article"], data["name"], data["count_ed"], data["price"],
         sid, mid, cid, data["discount"], data["count"], data["description"], data["photo"]))
# обновление продукта
def update_product(product_id, data):
    sid = get_or_create("supplier", "supplier", data["supplier"])
    mid = get_or_create("manufacturer", "manufacturer", data["manufacturer"])
    cid = get_or_create("category", "category", data["category"])
    db.exec(
        "UPDATE product SET article=%s, name=%s, count_ed=%s, price=%s, "
        "supplier=%s, manufacturer=%s, category=%s, discount=%s, count=%s, "
        "description=%s, photo=%s WHERE id=%s",
        (data["article"], data["name"], data["count_ed"], data["price"],
         sid, mid, cid, data["discount"], data["count"],
         data["description"], data["photo"], product_id))
# удаление продукта
def delete_product(product_id):
    db.exec("DELETE FROM product WHERE id = %s", (product_id,))