import socket  # noqa: F401
import threading

def handleClient(connection,address):
    while True:
        message = connection.recv(1024).decode("ascii")
        print(f"Received: {repr(message)}")  # See what you actually got
        
        if not message: # Finish when receive empty message
            break
        
        # now do something with the clientsocket
        connection.send(b"+PONG\r\n")
    
    connection.close()
    print(f"Connection with {address} ended")
    
    
def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    # Uncomment the code below to pass the first stage
    server_socket = socket.create_server(("localhost", 6379), reuse_port=True)

    while True:
        # accept connections from outside
        connection, address = server_socket.accept() # wait for client
        print(f"Connected to {address}")
        
        thread=threading.Thread(target=handleClient,args=(connection,address))
        thread.start()
    
        
if __name__ == "__main__":
    main()
