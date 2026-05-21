# LAMINOX DIZAYN BOT

LAMINOX mijozlari uchun Telegram bot — oshxona, shkaf va garderob modellarini
rang/material bilan oldindan ko'rish imkonini beradi.

---

## Xususiyatlari

- 3 kategoriya: Oshxona, Shkaf, Garderob
- Har birida 3 model (kengaytirilishi mumkin)
- 10 rang/material varianti
- Tanlangan kombinatsiyaga mos render rasm yuboradi
- Menejer bilan bog'lanish → telefon raqamini oladi → adminga lead yuboradi
- Lokal fayllar **yoki** GitHub / Cloudflare R2 URL orqali rasmlarni ko'rsatadi

---

## Tezkor ishga tushirish

### 1. Reponi klonlash

```bash
git clone https://github.com/KasperDon/LAMINOX_DIZAYN_BOT.git
cd LAMINOX_DIZAYN_BOT
```

### 2. Virtual muhit va kutubxonalar

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Muhit o'zgaruvchilarini sozlash

```bash
cp .env.example .env
```

`.env` faylini oching va quyidagilarni to'ldiring:

```env
BOT_TOKEN=123456789:AAF...          # @BotFather tokeni
ADMIN_CHAT_ID=-1001234567890        # Admin guruh yoki shaxsiy chat ID
RENDERS_BASE_URL=                   # Bo'sh = lokal papkadan
```

### 4. Renders papkasini yaratish

```bash
python setup_renders.py
```

Keyin `renders/` ichidagi papkalarga `.jpg` rasmlarni qo'ying.

### 5. Botni ishga tushirish

```bash
python bot.py
```

---

## Renders papka strukturasi

```
renders/
  oshxona/
    model1/
      yongoq.jpg        ← 🤎 Yong'oq
      oq.jpg            ← 🤍 Oq
      grafit.jpg        ← ⚫ Grafit
      qora_mat.jpg      ← 🖤 Qora mat
      eman.jpg          ← 🟤 Eman
      kulrang.jpg       ← 🌫 Kulrang
      krem.jpg          ← 🥛 Krem
      tabiiy_yogoch.jpg ← 🌰 Tabiiy yog'och
      oltin_eman.jpg    ← 🔶 Oltin eman
      antrasit.jpg      ← ⬛ Antrasit
    model2/
    model3/
  shkaf/
    model1/ ... model3/
  garderob/
    model1/ ... model3/
```

---

## GitHub raw URL orqali rasmlar

Rasmlarni GitHub repoga push qiling va `.env`ga qo'ying:

```env
RENDERS_BASE_URL=https://raw.githubusercontent.com/KasperDon/LAMINOX_DIZAYN_BOT/main
```

Bot rasmni quyidagi URL'dan yuklab yuboradi:
```
https://raw.githubusercontent.com/KasperDon/LAMINOX_DIZAYN_BOT/main/renders/oshxona/model1/yongoq.jpg
```

## Cloudflare R2 orqali rasmlar

```env
RENDERS_BASE_URL=https://pub-XXXXXXXXXXXX.r2.dev
```

---

## Railway deploy

### 1. GitHub reponi Railway'ga ulang

1. [railway.app](https://railway.app) ga kiring
2. **New Project → Deploy from GitHub repo**
3. Reponi tanlang

### 2. Muhit o'zgaruvchilarini Railway'ga kiriting

Railway dashboard → **Variables** bo'limiga:

| Kalit             | Qiymat               |
|-------------------|----------------------|
| `BOT_TOKEN`       | Bot tokeni           |
| `ADMIN_CHAT_ID`   | Admin chat ID        |
| `RENDERS_BASE_URL`| GitHub yoki R2 URL   |

### 3. Deploy

Railway `Procfile`ni o'qib `python bot.py` ni worker sifatida ishga tushiradi.

---

## Admin chat ID ni topish

1. [@userinfobot](https://t.me/userinfobot) ga `/start` yuboring → shaxsiy ID olinadi
2. Guruh uchun: botni guruhga qo'shing, `https://api.telegram.org/bot<TOKEN>/getUpdates` URLini oching, guruhga xabar yuboring va `chat.id`ni toping.

---

## Bot oqimi

```
/start
  └── Kategoriya tanlash (Oshxona / Shkaf / Garderob)
        └── Model tanlash (Model 1 / 2 / 3)
              └── Rang tanlash (10 variant)
                    └── Render rasm + tugmalar
                          ├── 📞 Menejer bilan bog'lanish
                          │     └── Telefon so'raladi → adminga lead
                          ├── 🔁 Boshqa rang tanlash
                          └── 🏠 Bosh menyu
```

---

## Modellarni kengaytirish

`bot.py` ichidagi `MODELS` lug'atiga yangi model qo'shing:

```python
MODELS = {
    "oshxona": {
        "model1": "Oshxona 1",
        "model2": "Oshxona 2",
        "model3": "Oshxona 3",
        "model4": "Oshxona 4",  # yangi
    },
    ...
}
```

Va `renders/oshxona/model4/` papkasiga rasmlarni qo'ying.
