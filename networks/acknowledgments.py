
class AcknowledgmentManager:

    def __init__(self):
        self.pending_messages = {}

    # Save a message that is waiting for confirmation
    def add_message(self, message_id, sender_id):
        self.pending_messages[message_id] = sender_id

    # Remove a message after receiving its ACK
    def confirm_message(self, message_id):

        if message_id in self.pending_messages:
            sender_id = self.pending_messages[message_id]

            del self.pending_messages[message_id]

            return sender_id

        return None
