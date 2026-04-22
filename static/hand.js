const socket = io();

const videoElement = document.getElementById('webcam');
const canvasElement = document.getElementById('handCanvas');
const canvasCtx = canvasElement.getContext('2d');

function onHandResults(results) {
    canvasCtx.clearRect(0, 0, canvasElement.width, canvasElement.height);
    
    if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
        for (const landmarks of results.multiHandLandmarks) {
            // Draw hand skeleton
            for (const lm of landmarks) {
                canvasCtx.beginPath();
                canvasCtx.arc(lm.x * canvasElement.width, lm.y * canvasElement.height, 6, 0, 2 * Math.PI);
                canvasCtx.fillStyle = '#ff88b5';
                canvasCtx.fill();
            }
            
            // Draw connecting lines
            const connections = [
                [0,1], [1,2], [2,3], [3,4],  // thumb
                [0,5], [5,6], [6,7], [7,8],  // index
                [0,9], [9,10], [10,11], [11,12],  // middle
                [0,13], [13,14], [14,15], [15,16],  // ring
                [0,17], [17,18], [18,19], [19,20]  // pinky
            ];
            
            canvasCtx.beginPath();
            canvasCtx.strokeStyle = '#ff69b4';
            canvasCtx.lineWidth = 3;
            connections.forEach(conn => {
                const start = landmarks[conn[0]];
                const end = landmarks[conn[1]];
                canvasCtx.moveTo(start.x * canvasElement.width, start.y * canvasElement.height);
                canvasCtx.lineTo(end.x * canvasElement.width, end.y * canvasElement.height);
            });
            canvasCtx.stroke();
            
            // Trigger animations based on hand movement
            const tipY = landmarks[8].y;
            
            // Lanterns (30% chance)
            if (Math.random() < 0.3) {
                if (window.createLantern) window.createLantern();
            }
            
            // Funny candle (5% chance)
            if (Math.random() < 0.05) {
                if (window.showFunnyCandle) window.showFunnyCandle();
            }
            
            // Send hand movement to server
            socket.emit('hand_move', { y: tipY, timestamp: Date.now() });
        }
    }
}

// Initialize MediaPipe Hands
const hands = new Hands({
    locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`
});

hands.setOptions({
    maxNumHands: 2,
    modelComplexity: 1,
    minDetectionConfidence: 0.5,
    minTrackingConfidence: 0.5
});

hands.onResults(onHandResults);

// Start camera
const camera = new Camera(videoElement, {
    onFrame: async () => {
        await hands.send({ image: videoElement });
    },
    width: 320,
    height: 240
});

camera.start();

console.log('✨ Hand tracking activated! Wave to make magic! ✨');