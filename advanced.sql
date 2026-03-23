SELECT u.name, SUM(m.total_cost) AS total_spent
FROM users u
JOIN MEAL_LOG m ON u.user_id = m.user_id
GROUP BY u.name;

SELECT f.food_name, COUNT(*) AS orders
FROM MEAL_LOG m
JOIN FOOD_ITEM f ON m.food_id = f.food_id
GROUP BY f.food_name
ORDER BY orders DESC;

SELECT u.name, SUM(m.total_cost) AS total_spent
FROM users u
JOIN MEAL_LOG m ON u.user_id = m.user_id
GROUP BY u.name
ORDER BY total_spent DESC
LIMIT 1;

SELECT f.food_name, AVG(r.rating_value) AS avg_rating
FROM RATING r
JOIN FOOD_ITEM f ON r.food_id = f.food_id
GROUP BY f.food_name;