import socket  # noqa: F401


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    # Uncomment the code below to pass the first stage
    server_socket = socket.create_server(("localhost", 6379), reuse_port=True)
    #server_socket.listen(10)
    # accept connections from outside
    connection, address = server_socket.accept() # wait for client
    print(f"Connected to {address}")
    
    while True:
        message = connection.recv(1024).decode("ascii")
        print(f"Received: {repr(message)}")  # See what you actually got
        
        if not message:
            break
        
        # now do something with the clientsocket
        connection.send(b"+PONG\r\n")
    
    connection.close()
    print(f"Connection with {address} ended")
    
        
if __name__ == "__main__":
    main()
