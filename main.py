import os
import cv2
import pandas as pd

VIDEO_PATH = "video.mp4"
OUT_CSV = "output.csv"


class ClickTracker:
    def __init__(self):
        self.clicked_point = None

    def on_mouse(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.clicked_point = (int(x), int(y))


def main():
    if not os.path.exists(VIDEO_PATH):
        raise FileNotFoundError(f"No encuentro {VIDEO_PATH}. Pon tu video como 'video.mp4' junto a main.py")

    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise RuntimeError("No pude abrir el video. Revisa el formato/codec de video.mp4")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or None
    fps = cap.get(cv2.CAP_PROP_FPS)

    print("=== Manual Point Tracker ===")
    print(f"Video: {VIDEO_PATH}")
    print(f"FPS: {fps}")
    print(f"Frames: {total_frames}")
    print("")
    print("Controles:")
    print(" - Clic izquierdo: guardar punto (x,y) y avanzar")
    print(" - N: saltar frame (guarda -1,-1) y avanzar")
    print(" - B: regresar 1 frame (para corregir)")
    print(" - Q o ESC: salir y guardar CSV")
    print("")

    tracker = ClickTracker()
    win = "Click to mark point (N skip, B back, Q quit)"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(win, tracker.on_mouse)

    # Guardamos registros como lista de dicts: frame, xcoor, ycoor
    records = []

    frame_idx = 0
    while True:
        # Si ya tenemos record para este frame por haber regresado, recorta
        if frame_idx < len(records):
            records = records[:frame_idx]

        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            break

        tracker.clicked_point = None

        # overlay
        overlay = frame.copy()
        h, w = overlay.shape[:2]
        txt1 = f"Frame: {frame_idx}" + (f"/{total_frames-1}" if total_frames else "")
        txt2 = "Click to set point | N skip | B back | Q quit"
        cv2.putText(overlay, txt1, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(overlay, txt2, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)

        while True:
            show = overlay.copy()

            # si ya clickeó, dibuja cruz
            if tracker.clicked_point is not None:
                x, y = tracker.clicked_point
                cv2.drawMarker(show, (x, y), (0, 255, 0), markerType=cv2.MARKER_CROSS, markerSize=25, thickness=2)
                cv2.putText(show, f"({x}, {y})", (x + 10, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2, cv2.LINE_AA)

            cv2.imshow(win, show)
            key = cv2.waitKey(20) & 0xFF

            # click: guardar y avanzar
            if tracker.clicked_point is not None:
                x, y = tracker.clicked_point
                records.append({"frame#": frame_idx, "xcoor": x, "ycoor": y})
                frame_idx += 1
                break

            # N: skip
            if key in (ord('n'), ord('N')):
                records.append({"frame#": frame_idx, "xcoor": -1, "ycoor": -1})
                frame_idx += 1
                break

            # B: back
            if key in (ord('b'), ord('B')):
                frame_idx = max(0, frame_idx - 1)
                break

            # Q / ESC: quit
            if key in (ord('q'), ord('Q'), 27):
                df = pd.DataFrame(records, columns=["frame#", "xcoor", "ycoor"])
                df.to_csv(OUT_CSV, index=False)
                print(f"\nGuardado: {OUT_CSV} ({len(df)} filas)")
                cap.release()
                cv2.destroyAllWindows()
                return

        # condición de fin
        if total_frames is not None and frame_idx >= total_frames:
            break

    df = pd.DataFrame(records, columns=["frame#", "xcoor", "ycoor"])
    df.to_csv(OUT_CSV, index=False)
    print(f"\nGuardado: {OUT_CSV} ({len(df)} filas)")
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
