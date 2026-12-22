import java.net.InetSocketAddress;
import java.net.Socket;
import java.io.*;

public class MyClient {
    private static final String ADDRESS = "127.0.0.1"; // Server IP
    private static final int PORT = 12345; // Server Port

    public static void main(String args[]) {
        try {
            Socket client = new Socket();
            client.connect(new InetSocketAddress(ADDRESS, PORT));

            InputStream in = client.getInputStream();
            OutputStream out = client.getOutputStream();

            BufferedReader consoleReader = new BufferedReader(new InputStreamReader(System.in));
            PrintWriter writer = new PrintWriter(out, true);

            String userInput;
            System.out.print("Enter text (or 'exit' to quit): ");
            while ((userInput = consoleReader.readLine()) != null) {
                writer.println(userInput);
                if (userInput.equalsIgnoreCase("exit")) {
                    break;
                }
                String serverResponse = new BufferedReader(new InputStreamReader(in)).readLine();
                System.out.println("Server echoed: " + serverResponse);
                System.out.print("Enter text (or 'exit' to quit): ");
            }

            client.close();
        } catch (IOException e) {
            System.out.println(e);
        }
    }
}
