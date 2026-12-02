
class DuplicateHandler:

    def __init__(self):
        self.received_messages = set()

    def is_duplicate(self, sender_id, message_id):

        message_key = sender_id + "_" + message_id

        if message_key in self.received_messages:
            return True

        self.received_messages.add(message_key)
        return False
