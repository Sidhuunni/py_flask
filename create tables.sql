CREATE DATABASE smart_mess;
USE smart_mess;

-- USER TABLE
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    monthly_budget DECIMAL(10,2),
    current_balance DECIMAL(10,2)
);

-- FOOD CATEGORY
CREATE TABLE FOOD_CATEGORY (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    category_name VARCHAR(50)
);

-- FOOD ITEM
CREATE TABLE FOOD_ITEM (
    food_id INT PRIMARY KEY AUTO_INCREMENT,
    food_name VARCHAR(50),
    price DECIMAL(10,2),
    category_id INT,
    FOREIGN KEY (category_id) REFERENCES FOOD_CATEGORY(category_id)
);

-- MEAL LOG
CREATE TABLE MEAL_LOG (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    food_id INT,
    quantity INT,
    total_cost DECIMAL(10,2),
    meal_date DATE,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (food_id) REFERENCES FOOD_ITEM(food_id)
);

-- RATING
CREATE TABLE RATING (
    rating_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    food_id INT,
    rating_value INT CHECK (rating_value BETWEEN 1 AND 5),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (food_id) REFERENCES FOOD_ITEM(food_id)
);

-- BUDGET_TRACKER
CREATE TABLE BUDGET_TRACKER (
    tracker_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    total_spent DECIMAL(10,2),
    remaining_balance DECIMAL(10,2),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);