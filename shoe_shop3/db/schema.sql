-- ============================================================
-- База данных: shoe_shop
-- Описание: система учёта продажи обуви
-- ============================================================

CREATE DATABASE IF NOT EXISTS shoe_shop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE shoe_shop;

-- ── СПРАВОЧНИКИ ───────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS role (
    id   INT PRIMARY KEY AUTO_INCREMENT,
    role VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS status (
    id     INT PRIMARY KEY AUTO_INCREMENT,
    status VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS supplier (
    id       INT PRIMARY KEY AUTO_INCREMENT,
    supplier VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS manufacturer (
    id           INT PRIMARY KEY AUTO_INCREMENT,
    manufacturer VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS category (
    id       INT PRIMARY KEY AUTO_INCREMENT,
    category VARCHAR(50) NOT NULL
);

-- ── АДРЕС ─────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS adress (
    id     INT PRIMARY KEY AUTO_INCREMENT,
    `index` INT NOT NULL,
    city   VARCHAR(50) NOT NULL,
    street VARCHAR(50) NOT NULL,
    house  INT NOT NULL
);

-- ── ПОЛЬЗОВАТЕЛИ ──────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS users (
    id         INT PRIMARY KEY AUTO_INCREMENT,
    role_id    INT NOT NULL,
    last_name  VARCHAR(50) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    sure_name  VARCHAR(50),
    login      VARCHAR(50) NOT NULL UNIQUE,
    password   VARCHAR(50) NOT NULL,
    FOREIGN KEY (role_id) REFERENCES role(id)
);

-- ── ТОВАР ─────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS product (
    id           INT PRIMARY KEY AUTO_INCREMENT,
    article      VARCHAR(50) NOT NULL UNIQUE,
    name         VARCHAR(50) NOT NULL,
    count_ed     VARCHAR(50) NOT NULL DEFAULT 'шт.',
    price        INT NOT NULL,
    supplier     INT NOT NULL,
    manufacturer INT NOT NULL,
    category     INT NOT NULL,
    discount     INT DEFAULT 0,
    count        INT DEFAULT 0,
    description  VARCHAR(255),
    photo        VARCHAR(50),
    FOREIGN KEY (supplier)     REFERENCES supplier(id),
    FOREIGN KEY (manufacturer) REFERENCES manufacturer(id),
    FOREIGN KEY (category)     REFERENCES category(id)
);

-- ── ЗАКАЗ ─────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS orders (
    id            INT PRIMARY KEY AUTO_INCREMENT,
    order_article VARCHAR(50),
    date_order    VARCHAR(50),
    date_deliver  VARCHAR(50),
    adress        INT NOT NULL,
    user_id       INT NOT NULL,
    code          INT,
    status        INT NOT NULL,
    FOREIGN KEY (adress)  REFERENCES adress(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (status)  REFERENCES status(id)
);

-- ── СОСТАВ ЗАКАЗА ─────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS order_item (
    id           INT PRIMARY KEY AUTO_INCREMENT,
    id_order     INT NOT NULL,
    id_product   INT NOT NULL,
    amount       INT NOT NULL DEFAULT 1,
    FOREIGN KEY (id_order)   REFERENCES orders(id),
    FOREIGN KEY (id_product) REFERENCES product(id)
);

-- ============================================================
-- НАЧАЛЬНЫЕ ДАННЫЕ
-- ============================================================

INSERT INTO role(role) VALUES ('Администратор'), ('Менеджер'), ('Клиент');

INSERT INTO status(status) VALUES
    ('Новый'), ('В обработке'), ('Отправлен'), ('Доставлен'), ('Отменён');

INSERT INTO supplier(supplier) VALUES ('Kari'), ('Обувь для вас');

INSERT INTO manufacturer(manufacturer) VALUES
    ('Kari'), ('Marco Tozzi'), ('Rieker'), ('Рос'), ('Alessio Nesca'), ('CROSBY');

INSERT INTO category(category) VALUES ('Женская обувь'), ('Мужская обувь');

-- Пользователи из user_import.xlsx
INSERT INTO users(role_id, last_name, first_name, sure_name, login, password) VALUES
(1, 'Никифорова',  'Весения',  'Николаевна', '94d5ous@gmail.com',    'uzWC67'),
(1, 'Сазонов',     'Руслан',   'Германович', 'uth4iz@mail.com',       '2L6KZG'),
(1, 'Одинцов',     'Серафим',  'Артёмович',  'yzls62@outlook.com',    'JlFRCZ'),
(2, 'Степанов',    'Михаил',   'Артёмович',  '1diph5e@tutanota.com',  '8ntwUp'),
(2, 'Ворсин',      'Петр',     'Евгеньевич', 'tjde7c@yahoo.com',      'YOyhfR'),
(2, 'Старикова',   'Елена',    'Павловна',   'wpmrc3do@tutanota.com', 'RSbvHv'),
(3, 'Тестовый',    'Клиент',   NULL,         'client@test.com',       '12345');

-- Товары из Tovar.xlsx
INSERT INTO product(article, name, count_ed, price, supplier, manufacturer, category, discount, count, description, photo) VALUES
('А112Т4','Ботинки','шт.',4990,1,1,1,3,6,'Женские Ботинки демисезонные kari','photos/1.jpg'),
('F635R4','Ботинки','шт.',3244,2,2,1,2,13,'Ботинки Marco Tozzi женские демисезонные, размер 39, цвет бежевый','photos/2.jpg'),
('H782T5','Туфли','шт.',4499,1,1,2,4,5,'Туфли kari мужские классика MYZ21AW-450A, размер 43, цвет: черный','photos/3.jpg'),
('G783F5','Ботинки','шт.',5900,1,4,2,2,8,'Мужские ботинки Рос-Обувь кожаные с натуральным мехом','photos/4.jpg'),
('J384T6','Ботинки','шт.',3800,2,3,2,2,16,'B3430/14 Полуботинки мужские Rieker','photos/5.jpg'),
('D572U8','Кроссовки','шт.',4100,2,4,2,3,6,'129615-4 Кроссовки мужские','photos/6.jpg'),
('F572H7','Туфли','шт.',2700,1,2,1,2,14,'Туфли Marco Tozzi женские летние, размер 39, цвет черный','photos/7.jpg'),
('D329H3','Полуботинки','шт.',1890,2,5,1,4,4,'Полуботинки Alessio Nesca женские 3-30797-47, размер 37, цвет: бордовый','photos/8.jpg'),
('B320R5','Туфли','шт.',4300,1,3,1,2,6,'Туфли Rieker женские демисезонные, размер 41, цвет коричневый','photos/9.jpg'),
('G432E4','Туфли','шт.',2800,1,1,1,3,15,'Туфли kari женские TR-YR-413017, размер 37, цвет: черный','photos/10.jpg'),
('S213E3','Полуботинки','шт.',2156,2,6,2,3,6,'407700/01-01 Полуботинки мужские CROSBY',NULL),
('E482R4','Полуботинки','шт.',1800,1,1,1,2,14,'Полуботинки kari женские MYZ20S-149, размер 41, цвет: черный',NULL),
('S634B5','Кеды','шт.',5500,2,6,2,3,0,'Кеды Caprice мужские демисезонные, размер 42, цвет черный',NULL),
('K345R4','Полуботинки','шт.',2100,2,6,2,2,3,'407700/01-02 Полуботинки мужские CROSBY',NULL),
('O754F4','Туфли','шт.',5400,2,3,1,4,18,'Туфли женские демисезонные Rieker артикул 55073-68/37',NULL),
('G531F4','Ботинки','шт.',6600,1,1,1,12,9,'Ботинки женские зимние ROMER арт. 893167-01 Черный',NULL),
('J542F5','Тапочки','шт.',500,1,1,2,13,0,'Тапочки мужские Арт.70701-55-67син р.41',NULL),
('B431R5','Ботинки','шт.',2700,2,3,2,2,5,'Мужские кожаные ботинки',NULL),
('P764G4','Туфли','шт.',6800,1,6,1,15,15,'Туфли женские, ARGO, размер 38',NULL),
('C436G5','Ботинки','шт.',10200,1,5,1,15,9,'Ботинки женские, ARGO, размер 40',NULL),
('F427R5','Ботинки','шт.',11800,2,3,1,15,11,'Ботинки на молнии с декоративной пряжкой FRAU',NULL),
('N457T5','Полуботинки','шт.',4600,1,6,1,3,13,'Полуботинки Ботинки черные зимние, мех',NULL),
('D364R4','Туфли','шт.',12400,1,1,1,16,5,'Туфли Luiza Belly женские Kate-lazo черные из натуральной замши',NULL),
('S326R5','Тапочки','шт.',9900,2,6,2,17,15,'Мужские кожаные тапочки Профиль',NULL),
('L754R4','Полуботинки','шт.',1700,1,1,1,2,7,'Полуботинки kari женские WB2020SS-26, размер 38, цвет: черный',NULL),
('M542T5','Кроссовки','шт.',2800,2,3,2,18,3,'Кроссовки мужские TOFA',NULL),
('D268G5','Туфли','шт.',4399,2,3,1,3,12,'Туфли Rieker женские демисезонные, размер 36, цвет коричневый',NULL),
('T324F5','Сапоги','шт.',4699,1,6,1,2,5,'Сапоги замша Цвет: синий',NULL),
('K358H6','Тапочки','шт.',599,1,3,2,20,2,'Тапочки мужские син р.41',NULL),
('H535R5','Ботинки','шт.',2300,2,3,1,2,7,'Женские Ботинки демисезонные',NULL);
