import cv2
import socket
import pickle
import struct
import threading
import tkinter as tk
from PIL import Image,ImageTk
import time


class VideoClient:
    def __init__(self,master,host='127.0.0.1',port=5000):
        self.master = master
        self.host = host
        self.port = port
        self.client_socket = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.client_socket.connect((self.host,self.port))

        self.client_label = tk.Label(master,text="Client Video Stream")
        self.client_label.pack()
        self.client_canvas = tk.Label(master)
        self.client_canvas.pack()

        self.thread = threading.Thread(target=self.send_video,daemon=True)
        self.thread.start()

    def send_video(self):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
        fps = 30
        delay = 1 / fps

        while cap.isOpened():
            ret,frame = cap.read()
            if not ret:
                break

            encode_param = [int(cv2.IMWRITE_JPEG_QUALITY),50]
            _,buffer = cv2.imencode('.jpg',frame,encode_param)
            frame_data = pickle.dumps(buffer)
            message_size = struct.pack("L",len(frame_data))
            self.client_socket.sendall(message_size + frame_data)

            self.update_client_canvas(frame)

            if cv2.waitKey(1) & 0xFF == 27:
                break
            time.sleep(delay)

        cap.release()
        self.client_socket.close()

    def update_client_canvas(self,frame):
        image = cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        image = Image.fromarray(image)
        image = ImageTk.PhotoImage(image)
        self.client_canvas.config(image=image)
        self.client_canvas.image = image


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Client Video Streaming")

    client = VideoClient(root)

    root.mainloop()
