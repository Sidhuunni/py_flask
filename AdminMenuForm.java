import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.sql.*;
import javax.swing.*;

public class AdminMenuForm extends JFrame {
    
    
    static final String DB_URL = "jdbc:mysql://localhost:3306/smart_mess";
    static final String USER = "root";
    static final String PASS = "Kuyimballa2";

    JTextField foodNameField, priceField, dateField;
    JComboBox<String> mealTypeCombo, dietTypeCombo;
    JButton addButton;

    public AdminMenuForm() {
        setTitle("Smart Mess - Java Admin Panel");
        setSize(400, 350);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLayout(new GridLayout(6, 2, 10, 10));

        add(new JLabel("  Food Name:"));
        foodNameField = new JTextField();
        add(foodNameField);

        add(new JLabel("  Price (₹):"));
        priceField = new JTextField();
        add(priceField);

        add(new JLabel("  Meal Type:"));
        String[] meals = {"Breakfast", "Lunch", "Snacks", "Dinner"};
        mealTypeCombo = new JComboBox<>(meals);
        add(mealTypeCombo);

        add(new JLabel("  Diet Type:"));
        String[] diets = {"Veg", "Non-Veg"};
        dietTypeCombo = new JComboBox<>(diets);
        add(dietTypeCombo);

        add(new JLabel("  Date (YYYY-MM-DD):"));
        dateField = new JTextField();
        add(dateField);

        addButton = new JButton("Schedule Meal");
        add(new JLabel("")); 
        add(addButton);

        addButton.addActionListener(new ActionListener() {
            public void actionPerformed(ActionEvent e) {
                scheduleMealInDatabase();
            }
        });
    }

    private void scheduleMealInDatabase() {
        String name = foodNameField.getText();
        double price = Double.parseDouble(priceField.getText());
        String mealType = mealTypeCombo.getSelectedItem().toString();
        String dietType = dietTypeCombo.getSelectedItem().toString();
        String date = dateField.getText();

        try {
            Connection conn = DriverManager.getConnection(DB_URL, USER, PASS);

            String sql = "{call Schedule_Menu(?, ?, ?, ?, ?)}";
            CallableStatement stmt = conn.prepareCall(sql);
            
            stmt.setString(1, name);
            stmt.setDouble(2, price);
            stmt.setString(3, mealType);
            stmt.setString(4, date);
            stmt.setString(5, dietType);

            stmt.execute();
            
            JOptionPane.showMessageDialog(this, "✅ Success: Meal Scheduled via Java JDBC!");
            
            stmt.close();
            conn.close();
            
            foodNameField.setText("");
            priceField.setText("");
            dateField.setText("");
            
        } catch (SQLException ex) {
            ex.printStackTrace();
            JOptionPane.showMessageDialog(this, "❌ Database Error: " + ex.getMessage());
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, "❌ Error: Please check your input format.");
        }
    }

    public static void main(String[] args) {
       
        SwingUtilities.invokeLater(() -> {
            new AdminMenuForm().setVisible(true);
        });
    }
}