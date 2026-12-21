# Kirdaar banane ki technique: research notes

Radha 3D (aur aage har kirdaar) ke liye kaunsi science aur kaunsa code. Har faisle ke saath uska source.

## 1. Shareer ka jhukna (skinning)
- **Linear blend skinning (LBS)** sabse aam hai, par jodon par maans pichakta hai ("candy wrapper", volume loss).
- **Dual quaternion skinning (DQS)**, Kavan et al. 2007: har haddi ka ghumaav dual quaternion ki tarah milaate hain; volume bacha rehta hai.
  `dhaancha.py` ab DQS use karta hai (`Dhaancha(v, f, dq=True)`).
- DQS jodon par thoda phool sakta hai (seena, kandha): zaroorat padi to LBS aur DQS ka mel, ya "optimized centers of rotation" (Disney Research).
- Sources: Autodesk Maya docs "Smooth skinning methods"; Kavan 2007; Disney Research "Real-time Skeletal Skinning with Optimized Centers of Rotation".

## 2. Vazan (skin weights)
- Hamara tareeka (sabse paas wali haddi, phir satah par failaana) wahi vichaar hai jo **Pinocchio** (Baran & Popovic, SIGGRAPH 2007) ka heat diffusion.
- Aage behtar: **Bounded Biharmonic Weights** (Jacobson 2011): chikne, 0-1 ke beech, bina ulte "kheench-dhakel" ke.

## 3. Chaal (walk)
- Abhi: treadmill par sine-wave chaal (FK).
- Agla: **paanv zameen par tike** (foot planting) aur aage badhna: har kadam ka paanv ka nishaan tay karo, phir jangh-ghutna-panja **do-haddi IK** se hal karo; kamar ka upar-neeche, aage-peeche, ghoomna alag curves se.
- Sources: Bruderlin & Calvert 1989 (KLAW: gait parameters se chaal); Coros et al. 2010 "Generalized Biped Walking Control".

## 4. Baal
- **Follow-The-Leader** (Muller, Chentanez, Kim 2012): har lat ek chain, har kadam par lambai pakki (baal khinchte nahi), hazaaron latein tez.
  Numpy + Blender Cycles mein yahi kiya ja chuka hai (ek 2026 paper). Ghunghraale baalon ke liye shape-constraint wale extensions.

## 5. Kapde
- Kaagaz wala XPBD engine (C) hi: odhni, lehenga, dupatta. Shareer se takraav (collision) aur ghera wale lehenge ke liye kamar par baandhna.

## 6. Shareer ka aakar
- Abhi: naap se SDF (capsule + ellipsoid, smooth union) → marching cubes → saaf mesh. Poora code.
- Vikalp (agar chehra/haath kaafi asli na bane): **MakeHuman** ka base mesh CC0 hai (koi bhi use, bina shart). Ye code nahi, ek taiyaar mesh hai, isliye abhi nahi liya.

## Faisla (21 Dec 2026): roop AI se, harkat code se
- Chehra code se (ellipsoid + capsule SDF) banaya: naap sahi baitha, par chehra putle jaisa hi raha. Sundar chehra niyam nahi, kala hai;
  studio bhi use sculpt ya scan karte hain. Prayog `kirdaar/radha/purana_prayog/` mein rakha hai.
- Ab: Radha ka 3D roop (shareer + chehra + rang) Gemini tasveer -> image-to-3D (Hunyuan3D, open source; ya Tripo/Meshy) se.
  Shareer saade tight kapdon mein aur baal kase hue, taaki lehenga, odhni aur baal code se alag ban sakein aur unme physics ho.
- Code ka kaam: dhaancha, vazan, DQS, chaal, bhaav, kapde (XPBD), baal (Follow-The-Leader), roshni, scenes.
