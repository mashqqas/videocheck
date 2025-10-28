import cv2
import socket
import pickle
import struct
import threading
import tkinter as tk
from PIL import Image,ImageTk


class VideoServer:
    def __init__(self,master,host='0.0.0.0',port=5000):
        self.master = master
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.server_socket.bind((self.host,self.port))
        self.server_socket.listen(4)  # Up to 4 clients
        print(f"Server running on {self.host}:{self.port}")

        self.client_frames = {}

        self.server_label = tk.Label(master,text="Server Video Streams")
        self.server_label.pack()

        self.canvas_frames = {}
        for i in range(1,5):
            label = tk.Label(master,text=f"Client {i}")
            label.pack()
            canvas = tk.Label(master)
            canvas.pack()
            self.canvas_frames[i] = canvas

        self.thread = threading.Thread(target=self.start,daemon=True)
        self.thread.start()

    def handle_client(self,conn,addr,client_id):
        print(f"Connection with {addr} (Client {client_id})")
        data = b""
        payload_size = struct.calcsize("L")

        while True:
            try:
                while len(data) < payload_size:
                    packet = conn.recv(4096)
                    if not packet:
                        raise ConnectionResetError
                    data += packet
                packed_msg_size = data[:payload_size]
                data = data[payload_size:]
                msg_size = struct.unpack("L",packed_msg_size)[0]

                while len(data) < msg_size:
                    packet = conn.recv(4096)
                    if not packet:
                        raise ConnectionResetError
                    data += packet
                frame_data = data[:msg_size]
                data = data[msg_size:]

                frame = cv2.imdecode(pickle.loads(frame_data),cv2.IMREAD_COLOR)
                self.update_server_canvas(frame,client_id)
            except:
                print(f"Client {client_id} disconnected.")
                break
        conn.close()

    def start(self):
        client_id = 1
        while client_id <= 4:
            conn,addr = self.server_socket.accept()
            threading.Thread(target=self.handle_client,args=(conn,addr,client_id),daemon=True).start()
            client_id += 1

    def update_server_canvas(self,frame,client_id):
        image = cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        image = Image.fromarray(image)
        image = ImageTk.PhotoImage(image)
        self.canvas_frames[client_id].config(image=image)
        self.canvas_frames[client_id].image = image


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Server Video Streaming")
    server = VideoServer(root)
    root.mainloop()
