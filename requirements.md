## Requirements

Develop a chat app with FE in React.js and BE in Python (FASTAPI)

Features:
- ability to create a chat room
- ability to list the available chat rooms
- user should be able to join any available chat rooms
- message sent in the chat room should be broadcasted to all the users without it being saved anywhere


Notes:
- make sure to use websockets for real time communication
- No Database required: No need to store the messages or maintain the history of messages but only broadcast to the users
- make sure to structure the FE & BE apps in its own/separate directories
- give me a single command to start both the FE & BE apps like a simple shell script should do
- make sure to write a cursor rules file with all these rules for FE & BE and mdc files wherever it is required


FE rules:
- make sure to develop separate components for reuse


BE rules:
- have a simple backend with websockets



Tasks:
- [x] Scaffold FastAPI backend project structure
- [x] Implement in-memory room manager and broadcast logic
- [x] Add REST endpoints: create room, list rooms
- [x] Add WebSocket endpoint for joining a room and broadcasting messages
- [x] Configure CORS for FE <-> BE
- [x] Add backend dependencies and run scripts
- [x] Scaffold React (Vite) frontend project structure
- [x] Build reusable components: RoomList, CreateRoomForm, ChatRoom, UsernameInput
- [x] Integrate WebSockets on the frontend
- [x] Add minimal styling and UX polish
- [x] Create single start.sh to launch FE & BE together
- [x] Add Cursor rules file capturing FE/BE rules
- [x] Add minimal READMEs and docs as needed
- [x] Run linter checks and fix any issues