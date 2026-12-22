import java.net.ServerSocket;
import java.net.Socket;
import java.io.*;

public class MyEchoServer {
    public static void main(String[] args) {
        int portNumber = 12345; // Server Port
        try (ServerSocket serverSocket = new ServerSocket(portNumber)) {
            System.out.println("Server is waiting for client connection......");

            while (true) {
                try (Socket socket = serverSocket.accept()) {
                    System.out.println("A new client is connected: " + socket);

                    BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
                    PrintWriter out = new PrintWriter(socket.getOutputStream(), true);

                    String clientInput;
                    while ((clientInput = in.readLine()) != null) {
                        System.out.println("Client sent: " + clientInput);
                        out.println(clientInput); // Echo back to the client
                    }
                } catch (IOException e) {
                    System.out.println(e);
                }
            }
        } catch (IOException e) {
            System.out.println(e);
        }
    }
}
