
import json


# Convert a Python dictionary into a JSON message
def encode_message(message_type, **fields):

    message = {
        "type": message_type
    }

    message.update(fields)

    return json.dumps(message)


# Convert a JSON message into a Python dictionary
def decode_message(raw_message):

    try:
        message = json.loads(raw_message)

        if not isinstance(message, dict):
            return None

        if "type" not in message:
            return None

        return message

    except (json.JSONDecodeError, TypeError):
        return None
