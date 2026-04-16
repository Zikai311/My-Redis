from typing import List, Any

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
