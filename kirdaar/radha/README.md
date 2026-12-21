# Radha (3D, realistic look) — abhi ruka hua (21 Dec 2026)

**Kahan ruke:** putla, dhaancha, DQS, chaal aur jaanch tool taiyaar. Chehra code se putle jaisa hi bana, isliye 3D roop image-to-3D
(Hugging Face par TRELLIS.2 ya Hunyuan3D-2) se lena tay hua. Aage: saade kapdon wali Gemini tasveer -> GLB -> yahi dhaancha lagana.
Detail: `docs/kirdaar-research.md`.

Radha ka 3D kirdaar, poora code se: shareer, haddiyon ka dhaancha, chaal, kapdon aur baalon ki physics, chehre ke bhaav.
Blender sirf roshni aur render ke liye, wo bhi Python code se.

## Design (`ref/`)
Gemini (Nano Banana) se bani tasveerein. Ye sirf naksha hain, film mein nahi jaati.

| File | Kaam |
|---|---|
| `1_design.jpg` | final roop: baingani zari lehenga, sunehri-gulaabi jhini odhni, maang-tikka, jhumke, haar, khule lahariyedaar baal |
| `2_turnaround.jpg` | saamne, bagal, peeche: shareer ka naap (teeno ek naap ke) |
| `3_chehra.jpg` | chehra saamne aur bagal se |
| `4_bhaav.jpg` | hansi, sharm, naraz (maan), udaas, hairaan, bolte hue |
| `5_kapde.jpg` | lehenga ka gol ghera, choli, odhni, gehne: kapdon ka asli kaat |
| `0_gaon_roop.jpg` | doosra pehnaava: gaon ka sada roop (lal ghagra, peeli choli, hari odhni, matki) |

## Swabhaav
Chanchal aur khush, swabhimaani (naraz ho to muh pher le, haath baandh le), sakhiyon ki mukhiya, judaai mein chup aur door dekhti.

## Chalana
```
python shareer.py      # naap se putla (mesh) -> out/shareer.npz, 1 s
python dekho.py 48     # Blender: saamne/bagal/teen-chauthai render + design sheet par milaan -> out/milan.jpg
python chalao.py 66 24 720   # dhaancha + chaal: putla chalta hua -> out/chaal.mp4 (7 min, 2 core)
python jaanch.py b           # jaanch: saamne/bagal/teen-chauthai har 3ra frame + dono jaanghon ki doori -> out/jaanch_b.jpg
```
(`bpy` wala python chahiye: `pip install bpy scikit-image opencv-python`)

## Steps
1. shareer (putla bana, `stills/1_putla.jpg`) + dhaancha aur chaal (`stills/2_chaal.jpg`)  2. chehra + baal  3. kapde + physics  4. chaal  5. bhaav + honth  6. library mein jodna

## Dhaancha kaise kaam karta hai (`dhaancha.py`)
- 23 haddiyan: kamar, pet, seena, gardan, sir, aur dono taraf kandha, baanh, kohni, haath, jangh, ghutna, panja.
- Har bindu pehle sabse paas wali haddi ka hota hai (moti haddiyon ki doori unki satah se naapi jaati hai).
- Phir ye vazan shareer ki satah par failaaya jaata hai: jod par dono taraf ka vazan barabar milta hai, kuch nahi phatta,
  aur jo hisse sirf chhoo rahe hain (jangh se jangh, haath se kulha) unka vazan aapas mein nahi milta.
- Chaal (`chaal()`): jangh, ghutne, panje, baanhein ulti disha mein, kamar ka ghoomna aur jhukna, upar-neeche uchhalna.

## Jaangh ki jaanch (seekha hua)
- Jangh ka upar ka hissa kamar ki haddi ko diya tha, isliye jaangh beech se kele jaisi mudti thi: ab jangh kulhe ke jod se hi uski hai.
- Vazan bahut door tak failaane se haddi rabar jaisi mudti hai: failaav 60 kadam (lagbhag 3 cm) rakha.
- Jaanghein upar zyada judi hon to chalte waqt beech mein jhilli ban jaati hai: sirf crotch par milti hain.
- Pindli (calf) haddi ke peeche: aage rakhne se ghutne ke neeche gaanth dikhti hai.
- Har badlaav ke baad `jaanch.py`: dono jaanghon ki kam se kam doori 0 se upar rahe (ek doosre mein na ghusein).
