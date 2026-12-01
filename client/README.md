# Web Client (Member 3)

A mobile-friendly web chat client. It connects to the server over a WebSocket and sends JSON messages.

## Files
| File | What it does |
|---|---|
| `index.html` | Page layout: login, conversation list, chat view, new-group dialog |
| `style.css` | Mobile-first styling (list *or* chat on phones, both side by side on laptops) |
| `app.js` | All the logic: connection, reconnect, outbox, de-duplication, rendering |

## Message format (JSON over WebSocket)
| `type` | Direction | Fields | Meaning |
|---|---|---|---|
| `hello` | client → server | `from` | "I am this user" (sent on every connect) |
| `sync_request` | client → server | `from`, `since` | "Send me everything after `since`" |
| `sync_response` | server → client | `messages[]` | Messages missed while offline |
| `chat` | both ways | `id`, `from`, `to`, `isGroup`, `timestamp`, `body` (+ `serverTs` from server) | A chat message. `to` is a username or a groupId |
| `ack` | server → client | `id` | "I stored your message" |
| `group_create` | client → server | `groupId`, `name`, `members[]` | Create a group |
| `group_info` | server → client | `groupId`, `name`, `members[]` | Group details |
| `users` | server → client | `all[]`, `online[]` | Known users and who is online |

## Design decisions
- **No message loss:** every sent message goes into an **outbox** and stays there until the server sends an `ack`. Anything still in the outbox is resent on reconnect.
- **No duplication:** every message has a unique `id`. The client keeps a set of IDs it has already shown and ignores repeats. The server does the same, so a resend is never stored twice.
- **Reconnect:** when the socket closes, the client retries with **exponential backoff** (1 s, 2 s, 4 s … up to 10 s). It also reconnects immediately when the phone's network comes back or the user returns to the tab.
- **Instant sync:** on every connect the client sends `sync_request` with the newest `serverTs` it has. The server replies with everything newer, so no manual refresh is needed.
- **Persistence:** chats and the outbox are saved in `localStorage`, so reloading the page loses nothing.
- **Safety:** message text is inserted with `textContent`, not `innerHTML`, so a message can't inject HTML or scripts.

## Running with the test server
```
cd test-server
npm install
npm start
```
Open the printed `http://<laptop-ip>:3000` address on each phone (all on the same Wi-Fi).
