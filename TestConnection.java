import java.sql.Connection;
import java.sql.DriverManager;

public class TestConnection {
    public static void main(String[] args) {
        try {
            Class.forName("com.mysql.cj.jdbc.Driver");
            
            Connection conn = DriverManager.getConnection("jdbc:mysql://localhost:3306/smart_mess", "root", "Kuyimballa2");
            
            System.out.println("✅ SUCCESS! Java is officially connected to MySQL!");
            conn.close();
        } catch (Exception e) {
            System.out.println("❌ FAILED: " + e.getMessage());
        }
    }
}