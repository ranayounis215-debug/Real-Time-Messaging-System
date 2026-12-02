
from networks.database import (
    create_table,
    save_message,
    get_messages,
    delete_message
)


class OfflineQueue:

    def __init__(self):
        # Make sure the database table exists
        create_table()

    # Save a message for an offline client
    def add_message(self, recipient_id, sender_id, message_id, message):

        save_message(
            recipient_id,
            sender_id,
            message_id,
            message
        )

    # Get all saved messages for a client
    def get_messages(self, client_id):

        return get_messages(client_id)

    # Remove a message after delivery is confirmed
    def remove_message(self, client_id, message_id):

        delete_message(client_id, message_id)
