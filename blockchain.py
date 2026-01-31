import hashlib
import datetime

class Block:
    def __init__(self, index, timestamp, product_id, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.product_id = product_id
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = str(self.index) + str(self.timestamp) + self.product_id + self.previous_hash
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), "Genesis Block", "0")

    def get_last_block(self):
        return self.chain[-1]

    def add_block(self, product_id):
        previous_block = self.get_last_block()
        new_block = Block(
            len(self.chain),
            str(datetime.datetime.now()),
            product_id,
            previous_block.hash
        )
        self.chain.append(new_block)
        return new_block

    def is_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.calculate_hash():
                return False

            if current.previous_hash != previous.hash:
                return False

        return True
