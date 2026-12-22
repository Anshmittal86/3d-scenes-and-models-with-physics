# 3D scenes and models with physics

Kahaniyon ke liye ek library: har ped, kaagaz, gaadi, mausam aur kirdaar **code se** bana hai — koi AI video, stock footage ya
download kiya texture nahi. Physics asli niyamon par: hawa, paani, gond, kapda.

Ye folder ek Claude skill bhi hai (`SKILL.md`): Claude ko "anime scene banao", "bargad ka ped", "deewar par poster" jaisi
baat par yahi library use karni hai.

## Naksha

| Folder | Kya hai | Guide |
|---|---|---|
| `engine/mausam/` (aangan) | gaon ka aangan: ek hi ghar, subah aur raat, do camera; ek-ek karke jalte diye, chulhe ki aag, dhuaan, jugnu | `references/aangan.md` |
| `engine/mausam/` | paanch mausam asli 3D pedon ke saath: dhoop (gulmohar), aandhi (khajoor, neem), baarish (kadamb), kohra (baans), barf (deodar); Radha par scene ki asli roshni; har scene mein kaagaz | `references/mausam.md` |
| `engine/bargad/` | asli jaise 3D bargad, paanch scene, hawa aur paani ki physics (Blender Cycles + C) | `references/bargad.md`, `references/bargad-physics.md` |
| `engine/kaagaz/` | poster, naukri board, akhbaar, hoarding, notice: chhapai code se, hawa mein chipke/aadhe chipke/pin/fatna/sadak par | `references/kaagaz.md` |
| `engine/kapda/` | duniya bhar ke kapde: bunai code se, har kapde ki apni physics (vazan, akdan, hawa ka paar hona), rassi par tah karke ya chimti se | `references/kapda.md` |
| `engine/gehne/` | gehne code se: jhumka, maang tikka, choodiyan, paayal, squash blossom, Maasai collar, torc; jhoolne ki physics aur ghungroo ki aawaz | `references/gehne.md` |
| `engine/jeev/` | kabootar 3D (adhoora, kaam ruka hua) | `engine/jeev/README.md` |
| `engine/anime/` | painted anime scenes: ped, ghaas, baadal, pahaad, raasta, baarish, mausam, cycle, rickshaw, thela, naav | `references/parts-kit.md` aur baaki |
| `kirdaar/radha/` | Radha 3D (ban raha hai): design sheets, aage shareer, kapde, chaal | `kirdaar/radha/README.md` |
| `kirdaar/rig25d/` | 2.5D kirdaar engine (tasveer ke hisson se), purani Radha film ka code | `kirdaar/rig25d/README.md` |
| `scripts/` | film banana, aawaz mix | `references/cloud-workspace.md`, `references/sound.md` |
| `references/` | har engine ki guide | |

Bade render, mp4 aur aawaz files repo mein nahi rakhte: wo GitHub Releases mein jaate hain.

## Niyam
- Har cheez code se; naam, brand, phone number sab nakli (jaise शहर नीलपुर, 00000-12345).
- Har engine ke saath: guide, ek-do stills, aur chalane ki command.
- Doosron ka code jahan use hua, unka license saath: `THIRD_PARTY.md`.
