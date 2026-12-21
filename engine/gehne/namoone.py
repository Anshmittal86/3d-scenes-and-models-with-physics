"""One sheet of every piece with its name and where it comes from: out/gehne_namoone.jpg"""
import cv2, numpy as np
from gehna import KHAZANA
T = []
for k, (name, place) in KHAZANA.items():
    a = cv2.imread(f'out/{k}.png'); a = cv2.resize(a, (480, 480), interpolation=cv2.INTER_AREA); b = np.full((56, 480, 3), 18, np.uint8)
    cv2.putText(b, name, (14, 26), cv2.FONT_HERSHEY_SIMPLEX, .72, (225, 225, 225), 1, cv2.LINE_AA); cv2.putText(b, place, (14, 48), cv2.FONT_HERSHEY_SIMPLEX, .5, (150, 170, 190), 1, cv2.LINE_AA); T.append(np.vstack([a, b]))
T.append(np.full_like(T[0], 18)); S = np.vstack([np.hstack(T[:4]), np.hstack(T[4:8])]); cv2.imwrite('out/gehne_namoone.jpg', S, [1, 90]); print(S.shape)
