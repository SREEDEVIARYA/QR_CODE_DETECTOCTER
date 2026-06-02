from flask import Flask, render_template, Response
import cv2

app = Flask(__name__)

camera = cv2.VideoCapture(0)
detector = cv2.QRCodeDetector()

def generate_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break

        data, bbox, _ = detector.detectAndDecode(frame)

        if bbox is not None:
            for i in range(len(bbox)):
                pt1 = tuple(bbox[i][0].astype(int))
                pt2 = tuple(bbox[(i+1) % len(bbox)][0].astype(int))
                cv2.line(frame, pt1, pt2, (0,255,0), 3)

            if data:
                cv2.putText(frame, data, (50,50),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1, (255,0,0), 2)

                print("QR Code Detected:", data)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == "__main__":
    app.run(debug=True)