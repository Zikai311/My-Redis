import socket  # noqa: F401
import threading
import time
from typing import List, Any


class DataBase:

    # Data are stored in key-value pairs
    # key : (value, expiry)

    def __init__(self) -> None:
        self.dataBase = {}

    def get(self, key):
        if key not in self.dataBase:
            return None
        else:
            value, expiry = self.dataBase[key]
            if expiry == None:
                return value
            elif expiry <= time.time():
                self.delete(key)
                return None
            else:
                return value
            
    def update(self, key, value, expiry=None):  # Expiry measured in sec
        self.dataBase[key] = (value, expiry)

    def delete(self, key):
        del self.dataBase[key]


class RESPParser:

    def __init__(self, data) -> None:
        self.data = data

    def parseSimpleString(self) -> str:  # like "+OK\r\n"
        pos = self.data.find("\r\n")
        return self.data[1:pos]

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
        elif self.data[0] == "+":
            return self.parseSimpleString()
        else:
            raise RuntimeError("Unknown RESP type")


def encodeBulkString(string: str) -> bytes:
    length = len(string)
    return f"${length}\r\n{string}\r\n".encode("ascii")


def encodeSimpleString(string: str) -> bytes:
    return f"+{string}\r\n".encode("ascii")

def encodeNullBulkString() -> bytes:
    return b"$-1\r\n"


def handleClient(connection, address):

    # Initialise the database
    db = DataBase()

    while True:
        message = connection.recv(1024).decode("ascii")
        print(f"Received: {repr(message)}")  # See what you actually got

        if not message:  # Finish when receive empty message
            break

        # now do something with the clientsocket

        # Extract the command and arguments
        parsedArray = RESPParser(message).parse()
        command = parsedArray[0]
        args = parsedArray[1:]

        # Dispatch the command
        if command == "PING":
            connection.send(b"+PONG\r\n")

        elif command == "ECHO":
            if len(args) != 1:
                raise RuntimeError(f"Expect 1 arguments received {len(args)}")
            connection.send(encodeBulkString(args[0]))

        elif command == "SET":
            if len(args) == 2:
                key, value = tuple(args)
                db.update(key, value)
                connection.send(encodeSimpleString("OK"))

            # Handle options of expiry
            # EX in sec | PX in milisec
            elif len(args) == 4:
                if args[2] == "EX":
                    key, value, expiry = args[0], args[1], float(args[3]) + time.time()
                    db.update(key, value, expiry)
                    connection.send(encodeSimpleString("OK"))
                                    
                elif args[2] == "PX":
                    key, value, expiry = (
                        args[0],
                        args[1],
                        float(args[3]) * 0.001 + time.time(),
                    )
                    db.update(key, value, expiry)
                    connection.send(encodeSimpleString("OK"))
                else:
                    raise RuntimeError(f"Unnknown Option {args[2]}")
            else:
                raise RuntimeError("Unable to resolve the command")

        elif command == "GET":
            if len(args) != 1:
                raise RuntimeError(f"Expect 1 arguments received {len(args)}")
            value = db.get(args[0])
            
            # Return nil if key not found or has been out dated
            if value==None:
                connection.send(encodeNullBulkString())
            else:
                connection.send(encodeBulkString(value))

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
    # s3 = "+OK\r\n"
    # p1 = RESPParser(s1)
    # p2 = RESPParser(s2)
    # print(p1.parse())
    # print(p2.parse())
    # p3=RESPParser(s3)
    # print(p3.parse())
