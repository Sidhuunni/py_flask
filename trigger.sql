DELIMITER //

CREATE TRIGGER update_balance
AFTER INSERT ON MEAL_LOG
FOR EACH ROW
BEGIN
    UPDATE users
    SET current_balance = current_balance - NEW.total_cost
    WHERE user_id = NEW.user_id;
END;
//

DELIMITER ;