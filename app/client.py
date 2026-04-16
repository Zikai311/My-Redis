import socket


def main():
    client=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
    client.connect(("localhost", 6379))

    for _ in range(10):
        client.send(b"*1\r\n$4\r\nPING\r\n")
        message=client.recv(1024)
        print(message)

    client.send(b"")
    client.close()
    
if __name__=="__main__":
    main()