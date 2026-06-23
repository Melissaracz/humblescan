import hashlib
import os
import sqlite3
from database import get_connection


# ── AUTH ──────────────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, hashed = stored.split(":")
        return hashlib.sha256((salt + password).encode()).hexdigest() == hashed
    except Exception:
        return False


def register_user(username: str, email: str, password: str, profile_image=None, role: str = "user") -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        password_hash = hash_password(password)

        profile_image_path = None
        if profile_image and not isinstance(profile_image, str):
            os.makedirs("uploads/profiles", exist_ok=True)
            profile_image_path = f"uploads/profiles/{username}_{profile_image.name}"
            with open(profile_image_path, "wb") as f:
                f.write(profile_image.read())

        cursor.execute(
            "INSERT INTO users (username, email, password_hash, role, profile_image_path) VALUES (?,?,?,?,?)",
            (username, email, password_hash, role, profile_image_path)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return {"success": True, "user_id": user_id, "username": username, "role": role, "profile_image_path": profile_image_path}
    except sqlite3.IntegrityError as e:
        conn.close()
        if "username" in str(e):
            return {"success": False, "error": "Gebruikersnaam bestaat al."}
        if "email" in str(e):
            return {"success": False, "error": "E-mail adres bestaat al."}
        return {"success": False, "error": str(e)}


def login_user(username: str, password: str) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    if not user:
        return {"success": False, "error": "Gebruiker niet gevonden."}
    if not verify_password(password, user["password_hash"]):
        return {"success": False, "error": "Onjuist wachtwoord."}
    return {
        "success": True,
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
        "email": user["email"],
        "profile_image_path": user["profile_image_path"],
    }


def ensure_admin_exists():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1")
    if not cursor.fetchone():
        conn.close()
        register_user("admin", "admin@humblescan.be", "admin123", role="admin")
    else:
        conn.close()


def update_profile_image(user_id: int, username: str, profile_image) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if profile_image:
            os.makedirs("uploads/profiles", exist_ok=True)
            profile_image_path = f"uploads/profiles/{username}_{profile_image.name}"
            with open(profile_image_path, "wb") as f:
                f.write(profile_image.read())

            cursor.execute(
                "UPDATE users SET profile_image_path = ? WHERE id = ?",
                (profile_image_path, user_id)
            )
            conn.commit()
            conn.close()
            return {"success": True, "profile_image_path": profile_image_path}
        else:
            conn.close()
            return {"success": False, "error": "Geen afbeelding geselecteerd."}
    except Exception as e:
        conn.close()
        return {"success": False, "error": str(e)}


# ── AI ANALYSE (rule-based) ───────────────────────────────────────────────────

SLECHTE_ADDITIEVEN = [
    "e102", "e104", "e110", "e120", "e122", "e123", "e124", "e129",
    "e131", "e132", "e133", "e150", "e151", "e155", "e160b", "e200",
    "e210", "e211", "e212", "e213", "e220", "e250", "e251", "e320",
    "e321", "e338", "e339", "e340", "e341", "e407", "e412", "e415",
    "e420", "e421", "e950", "e951", "e952", "e954", "e955", "e965",
    "aspartaam", "sucralose", "acesulfaam", "natriumnitriet", "kleurstof",
]

NEUTRALE_ADDITIEVEN = ["e300", "e301", "e302", "e306", "e307", "e308", "e309", "e330"]

NATUURLIJKE_BONUS = [
    "appel", "peer", "banaan", "aardbei", "bosbes", "mango", "pruim", "abrikoos",
    "wortel", "pompoen", "zoete aardappel", "spinazie", "erwtjes", "broccoli",
    "havermeel", "rijstmeel", "quinoa", "gerst", "mais", "volkoren",
    "dadels", "vijgen", "rozijnen",
]

SUIKER_ALIASSEN = [
    "suiker", "fructose", "glucosestroop", "honing", "maltose",
    "dextrose", "invertsuiker", "rietsuiker", "melasse",
]


def _analyze_ingredients(snack_id: int) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT ingredient_naam, hoeveelheid, is_additief FROM ingredienten WHERE snack_id = ?",
        (snack_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    score_mod = 0
    flags = []
    positief = []

    for row in rows:
        naam = row["ingredient_naam"].lower().strip()
        is_additief = row["is_additief"]

        if any(slecht in naam for slecht in SLECHTE_ADDITIEVEN):
            score_mod -= 15
            flags.append(f"⚠️ Schadelijk additief: {row['ingredient_naam']}")
        elif any(neutraal in naam for neutraal in NEUTRALE_ADDITIEVEN):
            score_mod -= 3
            flags.append(f"ℹ️ Additief aanwezig: {row['ingredient_naam']}")
        elif is_additief:
            score_mod -= 8
            flags.append(f"⚠️ Additief: {row['ingredient_naam']}")

        if any(suiker in naam for suiker in SUIKER_ALIASSEN):
            score_mod -= 10
            flags.append(f"🍬 Suiker gevonden: {row['ingredient_naam']}")

        if any(nat in naam for nat in NATUURLIJKE_BONUS):
            score_mod += 8
            positief.append(f"🌿 Natuurlijk ingrediënt: {row['ingredient_naam']}")

    return {"modifier": score_mod, "flags": flags, "positief": positief}


def _analyze_nutrition(snack_id: int) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM voedingswaarden WHERE snack_id = ?", (snack_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return {"modifier": 0, "flags": [], "positief": []}

    score_mod = 0
    flags = []
    positief = []

    suiker = row["suiker"] or 0
    vet = row["vet"] or 0
    vezels = row["vezels"] or 0
    eiwitten = row["eiwitten"] or 0
    zout = row["zout"] or 0
    verzadigd = row["verzadigd_vet"] or 0

    if suiker > 30:
        score_mod -= 20
        flags.append(f"🍬 Hoog suikergehalte: {suiker}g per 100g")
    elif suiker > 15:
        score_mod -= 10
        flags.append(f"🍬 Matig suikergehalte: {suiker}g per 100g")
    elif suiker < 5:
        score_mod += 10
        positief.append(f"✅ Laag suikergehalte: {suiker}g per 100g")

    if vezels > 5:
        score_mod += 12
        positief.append(f"✅ Rijke vezelbron: {vezels}g per 100g")
    elif vezels > 2.5:
        score_mod += 6
        positief.append(f"✅ Goede vezelbron: {vezels}g per 100g")
    else:
        score_mod -= 5
        flags.append(f"⚠️ Weinig vezels: {vezels}g per 100g")

    if verzadigd > 5:
        score_mod -= 10
        flags.append(f"⚠️ Hoog verzadigd vet: {verzadigd}g per 100g")

    if zout > 1.0:
        score_mod -= 15
        flags.append(f"🧂 Hoog zoutgehalte: {zout}g per 100g — niet aanbevolen voor baby's")
    elif zout > 0.3:
        score_mod -= 7
        flags.append(f"🧂 Matig zoutgehalte: {zout}g per 100g")
    else:
        score_mod += 8
        positief.append(f"✅ Laag zoutgehalte: {zout}g per 100g")

    if eiwitten > 5:
        score_mod += 5
        positief.append(f"✅ Goede eiwitbron: {eiwitten}g per 100g")

    return {"modifier": score_mod, "flags": flags, "positief": positief}


def _bepaal_label_en_advies(score: int, baby_safe: bool, flags: list, leeftijd_min: int) -> tuple:
    if score >= 80:
        label = "Uitstekend"
        advies = f"✅ Zeer gezonde keuze voor baby's vanaf {leeftijd_min} maanden."
    elif score >= 60:
        label = "Goed"
        advies = f"👍 Goede keuze, geschikt vanaf {leeftijd_min} maanden."
    elif score >= 40:
        label = "Matig"
        advies = f"⚠️ Matige gezondheidswaarde. Geef met mate."
    elif score >= 20:
        label = "Slecht"
        advies = f"❌ Weinig gezond. Beter alternatieven zoeken."
    else:
        label = "Zeer slecht"
        advies = "🚫 Sterk afgeraden voor baby's en peuters."

    if not baby_safe:
        advies += " ⚠️ Bevat mogelijk ongeschikte ingrediënten voor baby's."

    zout_warning = any("zout" in f.lower() for f in flags)
    if zout_warning:
        advies += " 🧂 Let op het zoutgehalte — baby's hebben maximaal 1g zout per dag nodig."

    return label, advies


def analyze_snack(snack_id: int) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM snacks WHERE id = ?", (snack_id,))
    snack = cursor.fetchone()
    conn.close()

    if not snack:
        return {"error": "Snack niet gevonden"}

    base_score = 50

    ing_result = _analyze_ingredients(snack_id)
    nut_result = _analyze_nutrition(snack_id)

    total_mod = ing_result["modifier"] + nut_result["modifier"]
    score = max(0, min(100, base_score + total_mod))

    all_flags = ing_result["flags"] + nut_result["flags"]
    all_positief = ing_result["positief"] + nut_result["positief"]

    baby_safe = score >= 40 and not any("🚫" in f or "Schadelijk" in f for f in all_flags)

    leeftijd_min = snack["leeftijd_min"] or 6
    label, advies = _bepaal_label_en_advies(score, baby_safe, all_flags, leeftijd_min)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO health_scores (snack_id, score, label, advies, baby_safe)
        VALUES (?,?,?,?,?)
        ON CONFLICT(snack_id) DO UPDATE SET
            score=excluded.score, label=excluded.label,
            advies=excluded.advies, baby_safe=excluded.baby_safe,
            berekend_op=CURRENT_TIMESTAMP
    """, (snack_id, score, label, advies, int(baby_safe)))
    conn.commit()
    conn.close()

    return {
        "snack_id": snack_id,
        "naam": snack["naam"],
        "score": score,
        "label": label,
        "advies": advies,
        "baby_safe": baby_safe,
        "waarschuwingen": all_flags,
        "positieven": all_positief,
    }


def analyze_all_snacks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM snacks")
    ids = [r["id"] for r in cursor.fetchall()]
    conn.close()
    for sid in ids:
        analyze_snack(sid)


def add_snack(naam: str, merk: str, beschrijving: str, categorie: str, leeftijd_min: int,
              ingredienten_list: list, voedingswaarden_dict: dict, image_path: str = None) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Insert snack
        cursor.execute(
            "INSERT INTO snacks (naam, merk, beschrijving, categorie, leeftijd_min, image_path) VALUES (?,?,?,?,?,?)",
            (naam, merk, beschrijving, categorie, leeftijd_min, image_path)
        )
        snack_id = cursor.lastrowid

        # Insert ingredients
        for ing in ingredienten_list:
            cursor.execute(
                "INSERT INTO ingredienten (snack_id, ingredient_naam, hoeveelheid, is_additief, is_allergeen) VALUES (?,?,?,?,?)",
                (snack_id, ing["naam"], ing["hoeveelheid"], ing["is_additief"], ing["is_allergeen"])
            )

        # Insert nutritional values
        cursor.execute(
            """INSERT INTO voedingswaarden 
               (snack_id, calorieën, suiker, vet, verzadigd_vet, vezels, eiwitten, zout) 
               VALUES (?,?,?,?,?,?,?,?)""",
            (snack_id, voedingswaarden_dict["calorieën"], voedingswaarden_dict["suiker"],
             voedingswaarden_dict["vet"], voedingswaarden_dict["verzadigd_vet"],
             voedingswaarden_dict["vezels"], voedingswaarden_dict["eiwitten"],
             voedingswaarden_dict["zout"])
        )

        conn.commit()
        conn.close()
        return {"success": True, "snack_id": snack_id}
    except Exception as e:
        conn.close()
        return {"success": False, "error": str(e)}
