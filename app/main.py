import socket  # noqa: F401
import threading
from typing import List, Any


class RESPParser:

    def __init__(self, data) -> None:
        self.data = data

    def parseBulkString(self) -> str:  # like "$4\r\nECHO\r\n"

        # Extract the number indicating the string length
        length = int(self.data[1 : self.data.find("\r\n")])

        # Extract the content of the string
        start = self.data.find("\r\n") + 2
        end = start + length
        return self.data[start:end]

    def parseArray(self) -> List[Any]:  # like "*2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n"

        # Extract the number indicating the array length
        length = int(self.data[1 : self.data.find("\r\n")])

        # create a list as to contain the content of the array
        # log the current position in the raw data
        lst = []
        pos = self.data.find("\r\n") + 2

        # loop through the contents of the array and update the position
        for _ in range(length):
            if self.data[pos] == "$":
                BulkString = RESPParser(self.data[pos:]).parseBulkString()
                lst.append(BulkString)
            else:
                raise RuntimeError("Unknown type of type in RESP")

            # Update the pos to jump over the next two \r\n
            pos += self.data[pos:].find("\r\n") + 2
            pos += self.data[pos:].find("\r\n") + 2

        return lst

    def parse(self):

        # Selecting the proper parser
        if self.data[0] == "*":
            return self.parseArray()
        elif self.data[0] == "$":
            return self.parseBulkString()
        else:
            raise RuntimeError("Unknown RESP type")

def encodeBulkString(string:str)->bytes:
    length=len(string)
    return f"${length}\r\n{string}\r\n".encode("ascii")
    

def handleClient(connection, address):
    while True:
        message = connection.recv(1024).decode("ascii")
        print(f"Received: {repr(message)}")  # See what you actually got

        if not message:  # Finish when receive empty message
            break
        
        # Extract the command and arguments
        parsedArray=RESPParser(message).parse()
        command = parsedArray[0]
        args=parsedArray[1:]
        
        # Dispatch the command
        if command=="Ping":
            connection.send(b"+PONG\r\n")
        
        elif command=="ECHO":
            if len(args)>=1 :
                raise RuntimeError("Too many arguments")
            connection.send(encodeBulkString(args[0]))
        
        # now do something with the clientsocket
        # connection.send(b"+PONG\r\n")

        # Receive command like *2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n.

    connection.close()
    print(f"Con nection with {address} ended")


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")
    # Initialise the server
    server_socket = socket.create_server(("localhost", 6379), reuse_port=True)

    while True:
        # Accept connections from outside
        connection, address = server_socket.accept()  # wait for client
        print(f"Connected to {address}")

        thread = threading.Thread(target=handleClient, args=(connection, address))
        thread.start()


if __name__ == "__main__":
    main()
    # s1 = "*2\r\n$4\r\nECHO\r\n$3\r\nhey\r\n"
    # s2 = "$4\r\nECHO\r\n"
    # p1 = RESPParser(s1)
    # p2 = RESPParser(s2)
    # print(p1.parse())
    # print(p2.parse())
