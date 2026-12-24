
package Proyecto;
import java.sql.Connection;
import java.sql.DriverManager;



public class Conexion_Bd {
    public static Connection getCon(){
        try {
            Class.forName("org.sqlite.JDBC");
            Connection con = DriverManager.getConnection("jdbc:sqlite:C:/Users/PC/Documents/db/SistemaBiblioteca.s3db");
            return con;
        } catch (Exception e) {
            System.out.println(e);
            return null;
        }
    }
}
    
    

