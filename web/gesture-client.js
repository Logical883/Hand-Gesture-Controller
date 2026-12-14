// Connects a page to server.py. Shared by every page in this folder.
//   onGesture(name)      is called for each gesture received
//   onStatus(connected)  is called when the connection opens or closes
function connectGestures(onGesture, onStatus) {
  const socket = new WebSocket("ws://127.0.0.1:8765");
  socket.onopen = () => onStatus(true);
  socket.onmessage = (event) => onGesture(JSON.parse(event.data).gesture);
  socket.onclose = () => {
    onStatus(false);
    // Keep trying until the server is back.
    setTimeout(() => connectGestures(onGesture, onStatus), 1000);
  };
}
