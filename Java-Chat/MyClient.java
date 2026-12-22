// MyClient.java
import java.io.*;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

public class MyClient {

    private static final int PORT = 12346;
    static final List<PrintWriter> clientWriters = new ArrayList<>(); // package-private

    public static void main(String[] args) {
        try (ServerSocket serverSocket = new ServerSocket(PORT)) {
            System.out.println("Server is waiting for client connections...");

            while (true) {
                try {
                    Socket clientSocket = serverSocket.accept();
                    System.out.println("A new client is connected: " + clientSocket);

                    PrintWriter clientWriter = new PrintWriter(clientSocket.getOutputStream(), true);
                    clientWriters.add(clientWriter);

                    new ServerThread(clientSocket, clientWriter).start();
                } catch (IOException e) {
                    System.out.println("Error accepting client connection: " + e);
                }
            }
        } catch (IOException e) {
            System.out.println("Error creating server socket: " + e);
        }
    }

    static void removeClientWriter(PrintWriter writer) {
        synchronized (clientWriters) {
            clientWriters.remove(writer);
        }
    }

    static void broadcastMessage(String message, PrintWriter sender) {
        synchronized (clientWriters) {
            for (PrintWriter writer : clientWriters) {
                if (writer != sender && !writer.checkError()) {
                    writer.println(message);
                }
            }
        }
    }
}

class ServerThread extends Thread {

    private Socket clientSocket;
    private BufferedReader clientReader;
    private PrintWriter clientWriter;

    public ServerThread(Socket socket, PrintWriter clientWriter) {
        this.clientSocket = socket;
        this.clientWriter = clientWriter;

        try {
            this.clientReader = new BufferedReader(new InputStreamReader(socket.getInputStream()));
        } catch (IOException e) {
            System.out.println("Error creating input stream: " + e);
        }
    }

    @Override
    public void run() {
        try {
            String clientInput;
            while ((clientInput = clientReader.readLine()) != null) {
                System.out.println("Client sent: " + clientInput);

                // Echo back to the client
                clientWriter.println(clientInput);

                // Broadcast the message to other clients
                MyClient.broadcastMessage(clientInput, clientWriter);
            }
        } catch (IOException e) {
            System.out.println("Error reading from client: " + e);
        } finally {
            try {
                clientSocket.close();
                System.out.println("Connection with client closed: " + clientSocket);
                MyClient.removeClientWriter(clientWriter);
            } catch (IOException e) {
                System.out.println("Error closing client socket: " + e);
            }
        }
    }
}
