// Connects a page to server.py. Shared by every page in this folder.
//   onGesture(name)      is called for each gesture received
//   onStatus(connected)  is called when the connection opens or closes
//   onHand(x)            optional: hand position, 0 (left) to 1 (right)
function connectGestures(onGesture, onStatus, onHand) {
  const socket = new WebSocket("ws://127.0.0.1:8765");
  socket.onopen = () => onStatus(true);
  socket.onmessage = (event) => {
    const message = JSON.parse(event.data);
    if (message.gesture) onGesture(message.gesture);
    else if (onHand) onHand(message.hand_x);
  };
  socket.onclose = () => {
    onStatus(false);
    // Keep trying until the server is back.
    setTimeout(() => connectGestures(onGesture, onStatus, onHand), 1000);
  };
}
