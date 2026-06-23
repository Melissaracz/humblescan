import sqlite3
import os

DB_PATH = "snacks.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            profile_image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS snacks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            naam TEXT NOT NULL,
            merk TEXT,
            beschrijving TEXT,
            categorie TEXT,
            leeftijd_min INTEGER DEFAULT 6,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS ingredienten (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            snack_id INTEGER NOT NULL,
            ingredient_naam TEXT NOT NULL,
            hoeveelheid TEXT,
            is_additief INTEGER DEFAULT 0,
            is_allergeen INTEGER DEFAULT 0,
            FOREIGN KEY (snack_id) REFERENCES snacks(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS voedingswaarden (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            snack_id INTEGER UNIQUE NOT NULL,
            calorieën REAL DEFAULT 0,
            suiker REAL DEFAULT 0,
            vet REAL DEFAULT 0,
            verzadigd_vet REAL DEFAULT 0,
            vezels REAL DEFAULT 0,
            eiwitten REAL DEFAULT 0,
            zout REAL DEFAULT 0,
            FOREIGN KEY (snack_id) REFERENCES snacks(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS health_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            snack_id INTEGER UNIQUE NOT NULL,
            score INTEGER DEFAULT 0,
            label TEXT,
            advies TEXT,
            baby_safe INTEGER DEFAULT 0,
            berekend_op TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (snack_id) REFERENCES snacks(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS winkels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            naam TEXT NOT NULL,
            website TEXT
        );

        CREATE TABLE IF NOT EXISTS snack_prijzen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            snack_id INTEGER NOT NULL,
            winkel_id INTEGER NOT NULL,
            prijs REAL,
            beschikbaar INTEGER DEFAULT 1,
            FOREIGN KEY (snack_id) REFERENCES snacks(id),
            FOREIGN KEY (winkel_id) REFERENCES winkels(id)
        );

        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            snack_id INTEGER,
            tekst TEXT,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (snack_id) REFERENCES snacks(id)
        );

        CREATE TABLE IF NOT EXISTS likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            UNIQUE(post_id, user_id),
            FOREIGN KEY (post_id) REFERENCES posts(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            tekst TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)

    conn.commit()
    conn.close()

    # Migratie: voeg profile_image_path kolom toe als deze niet bestaat
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    if "profile_image_path" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN profile_image_path TEXT")
        conn.commit()
    conn.close()


def seed_demo_data():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM snacks")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    snacks_data = [
        # Bestaande data
        ("Hipp Organic Fruitsnack", "HiPP", "Zachte fruitreepjes voor baby's vanaf 12 maanden", "fruitsnack", 12),
        ("Organix Mini Oatcakes", "Organix", "Mini haverkoekjes zonder toegevoegde suiker", "koekje", 7),
        ("Ella's Kitchen Melty Puffs", "Ella's Kitchen", "Maïspuffs met groenten, oplost in de mond", "puff", 7),
        ("Kiddylicious Fruit Wriggles", "Kiddylicious", "Fruitgummi met toegevoegde vitamines", "gummi", 12),
        ("Cow & Gate Banana Porridge", "Cow & Gate", "Bananenbrij verrijkt met ijzer en vitamines", "pap", 4),
        ("Heinz Farley's Rusks", "Heinz", "Klassieke baby beschuiten met melk", "beschuit", 4),
        ("Holle Fruit Bar", "Holle", "Biologische fruitreep met dadels en appel", "fruitreep", 12),
        ("Happy Baby Puffs", "Happy Baby", "Biologische rijstpuffs met groenten", "puff", 8),

        # Nutrilon
        ("Nutrilon Profutura 1", "Nutrilon", "Zuigelingenmelk met HMO's en prebiotica", "melk", 0),
        ("Nutrilon Profutura 2", "Nutrilon", "Opvolgmelk met HMO's en DHA", "melk", 6),
        ("Nutrilon Profutura 3", "Nutrilon", "Groeimelk voor peuters", "melk", 12),
        ("Nutrilon Prosyneo HA 1", "Nutrilon", "Hypoallergene zuigelingenmelk met probiotica", "melk", 0),
        ("Nutrilon Omneo 1", "Nutrilon", "Zuigelingenmelk voor baby's met harde stoelgang", "melk", 0),

        # NAN
        ("NAN Optipro 1", "NAN", "Zuigelingenmelk met Bifidus BL probiotica", "melk", 0),
        ("NAN Optipro 2", "NAN", "Opvolgmelk met probiotica en DHA", "melk", 6),
        ("NAN Optipro 3", "NAN", "Groeimelk met probiotica", "melk", 12),
        ("NAN SupremePro 1", "NAN", "Premium zuigelingenmelk met HMO's", "melk", 0),
        ("NAN ExpertPro HA 1", "NAN", "Hypoallergene zuigelingenmelk", "melk", 0),

        # HiPP
        ("HiPP Bio Combiotik 1", "HiPP", "Biologische zuigelingenmelk met probiotica", "melk", 0),
        ("HiPP Bio Combiotik 2", "HiPP", "Biologische opvolgmelk met probiotica", "melk", 6),
        ("HiPP Bio Combiotik 3", "HiPP", "Biologische groeimelk", "melk", 12),
        ("HiPP HA Combiotik 1", "HiPP", "Hypoallergene biologische zuigelingenmelk", "melk", 0),
        ("HiPP Anti-Reflux", "HiPP", "Verdikte melk voor baby's met reflux", "melk", 0),

        # Babybio
        ("Babybio Primea 1", "Babybio", "Biologische zuigelingenmelk zonder palmolie", "melk", 0),
        ("Babybio Primea 2", "Babybio", "Biologische opvolgmelk zonder palmolie", "melk", 6),
        ("Babybio Primea 3", "Babybio", "Biologische groeimelk zonder palmolie", "melk", 12),
        ("Babybio Optima 1", "Babybio", "Premium biologische zuigelingenmelk", "melk", 0),
        ("Babybio Caprea 1", "Babybio", "Biologische geitenmelk voor baby's", "melk", 0),

        # Olvarit
        ("Olvarit Wortel", "Olvarit", "Eenvoudige wortelpuree voor baby's", "groentepotje", 4),
        ("Olvarit Wortel Aardappel Kip", "Olvarit", "Groente- en kipmaaltijd", "maaltijdpotje", 6),
        ("Olvarit Appel Banaan", "Olvarit", "Fruitpotje met appel en banaan", "fruitpotje", 4),
        ("Olvarit Spaghetti Bolognese", "Olvarit", "Pasta met tomaat en rundvlees", "maaltijdpotje", 8),
        ("Olvarit Lasagne Groenten Rundvlees", "Olvarit", "Peutermaaltijd met lasagne en rundvlees", "maaltijdpotje",
         12),

        # Bambix
        ("Bambix Fijne Granen Natuur", "Bambix", "Babygranen zonder toegevoegde suiker", "pap", 6),
        ("Bambix Pap 8 Granen", "Bambix", "Meergranenpap verrijkt met vitamines", "pap", 6),
        ("Bambix Goede Nacht Pap Biscuit", "Bambix", "Avondpap met biscuit", "pap", 6),
        ("Bambix Ontbijtpap Volkoren", "Bambix", "Volkoren ontbijtgranen voor baby's", "pap", 6),
        ("Bambix My First Muesli", "Bambix", "Eerste muesli voor peuters", "muesli", 12),
    ]

    snacks_data.extend ([
        ("Ella's Kitchen Banana Baby Brekkie", "Ella's Kitchen", "Havermoutpap met banaan voor baby's", "pap", 6),
        ("Ella's Kitchen Strawberry Baby Brekkie", "Ella's Kitchen", "Ontbijtpap met aardbei en banaan", "pap", 6),
        ("Ella's Kitchen Carrot Melty Sticks", "Ella's Kitchen", "Smeltende maïssticks met wortel", "puff", 7),
        ("Ella's Kitchen Sweetcorn Melty Puffs", "Ella's Kitchen", "Maïspuffs met zoete maïs", "puff", 7),
        ("Ella's Kitchen Tomato Melty Puffs", "Ella's Kitchen", "Luchtige tomatenpuffs voor baby's", "puff", 7),
        ("Ella's Kitchen Mangoes Mangoes Mangoes", "Ella's Kitchen", "Fruitpuree van mango", "fruitpuree", 4),
        ("Ella's Kitchen Apples Apples Apples", "Ella's Kitchen", "Fruitpuree van appel", "fruitpuree", 4),
        ("Ella's Kitchen Pears Pears Pears", "Ella's Kitchen", "Fruitpuree van peer", "fruitpuree", 4),
        ("Ella's Kitchen Bananas Bananas Bananas", "Ella's Kitchen", "Fruitpuree van banaan", "fruitpuree", 4),
        ("Ella's Kitchen The Purple One Smoothie", "Ella's Kitchen", "Smoothie met banaan, bosbes en appel", "smoothie",
         12),
    ])

    for s in snacks_data:
        cursor.execute(
            "INSERT INTO snacks (naam, merk, beschrijving, categorie, leeftijd_min) VALUES (?,?,?,?,?)", s
        )

    ingredienten_data = [
        (1, "Appel", "60%", 0, 0),
        (1, "Peer", "30%", 0, 0),
        (1, "Citroensap", "5%", 0, 0),
        (1, "Ascorbinezuur (E300)", "1%", 1, 0),
        (2, "Havermeel", "70%", 0, 0),
        (2, "Zonnebloemolie", "10%", 0, 0),
        (2, "Rijstmeel", "15%", 0, 0),
        (3, "Maïsmeel", "55%", 0, 0),
        (3, "Pompoen", "20%", 0, 0),
        (3, "Wortel", "15%", 0, 0),
        (3, "Zonnebloemolie", "8%", 0, 0),
        (4, "Glucosestroop", "35%", 0, 0),
        (4, "Suiker", "20%", 0, 0),
        (4, "Gelatine", "15%", 0, 0),
        (4, "Kleurstof (E120)", "0.5%", 1, 0),
        (4, "Aroma's", "1%", 1, 0),
        (5, "Volkoren havermeel", "60%", 0, 0),
        (5, "Banaan", "25%", 0, 0),
        (5, "Magere melk", "10%", 0, 1),
        (6, "Tarwebloem", "65%", 0, 1),
        (6, "Suiker", "15%", 0, 0),
        (6, "Volle melkpoeder", "10%", 0, 1),
        (7, "Dadels", "45%", 0, 0),
        (7, "Appel", "35%", 0, 0),
        (7, "Rijstmeel", "15%", 0, 0),
        (8, "Biologisch rijstmeel", "70%", 0, 0),
        (8, "Biologische erwtjes", "20%", 0, 0),
        (8, "Zonnebloemolie", "8%", 0, 0),
    ]
    ingredienten_data.extend([

        # Nutrilon Profutura 1 (9)
        (9, "Lactose", "0%", 0, 1),
        (9, "Magere melk", "0%", 0, 1),
        (9, "Gedemineraliseerde wei", "0%", 0, 1),
        (9, "Melkvet", "0%", 0, 1),
        (9, "Plantaardige oliën", "0%", 0, 0),
        (9, "GOS/FOS", "0%", 0, 0),
        (9, "2'-FL HMO", "0%", 0, 0),
        (9, "Visolie (DHA)", "0%", 0, 1),

        # Nutrilon Profutura 2 (10)
        (10, "Lactose", "0%", 0, 1),
        (10, "Magere melk", "0%", 0, 1),
        (10, "Wei-eiwitten", "0%", 0, 1),
        (10, "Melkvet", "0%", 0, 1),
        (10, "Plantaardige oliën", "0%", 0, 0),
        (10, "GOS/FOS", "0%", 0, 0),
        (10, "DHA", "0%", 0, 0),

        # Nutrilon Profutura 3 (11)
        (11, "Lactose", "0%", 0, 1),
        (11, "Magere melk", "0%", 0, 1),
        (11, "Melkvet", "0%", 0, 1),
        (11, "Plantaardige oliën", "0%", 0, 0),
        (11, "DHA", "0%", 0, 0),

        # Nutrilon Prosyneo HA 1 (12)
        (12, "Lactose", "0%", 0, 1),
        (12, "Gehydrolyseerd wei-eiwit", "0%", 0, 1),
        (12, "Palmolie", "0%", 0, 0),
        (12, "Kokosolie", "0%", 0, 0),
        (12, "GOS/FOS", "0%", 0, 0),
        (12, "Bifidobacterium breve", "0%", 0, 0),

        # Nutrilon Omneo 1 (13)
        (13, "Lactose", "0%", 0, 1),
        (13, "Gedeeltelijk gehydrolyseerde wei", "0%", 0, 1),
        (13, "Plantaardige oliën", "0%", 0, 0),
        (13, "GOS/FOS", "0%", 0, 0),

        # NAN Optipro 1 (14)
        (14, "Gedemineraliseerde melkwei", "0%", 0, 1),
        (14, "Magere melk", "0%", 0, 1),
        (14, "Lactose", "0%", 0, 1),
        (14, "Zonnebloemolie", "0%", 0, 0),
        (14, "Koolzaadolie", "0%", 0, 0),
        (14, "Bifidus BL", "0%", 0, 0),

        # NAN Optipro 2 (15)
        (15, "Melkwei", "0%", 0, 1),
        (15, "Magere melk", "0%", 0, 1),
        (15, "Lactose", "0%", 0, 1),
        (15, "Plantaardige oliën", "0%", 0, 0),

        # NAN Optipro 3 (16)
        (16, "Melkbestanddelen", "0%", 0, 1),
        (16, "Lactose", "0%", 0, 1),
        (16, "Plantaardige oliën", "0%", 0, 0),

        # NAN SupremePro 1 (17)
        (17, "Lactose", "0%", 0, 1),
        (17, "Melkeiwitten", "0%", 0, 1),
        (17, "HMO's", "0%", 0, 0),
        (17, "Probiotica", "0%", 0, 0),

        # NAN ExpertPro HA 1 (18)
        (18, "Gehydrolyseerd wei-eiwit", "0%", 0, 1),
        (18, "Lactose", "0%", 0, 1),
        (18, "Plantaardige oliën", "0%", 0, 0),

        # HiPP Bio Combiotik 1 (19)
        (19, "Magere melk", "0%", 0, 1),
        (19, "Weipoeder", "0%", 0, 1),
        (19, "Lactose", "0%", 0, 1),
        (19, "Palmolie", "0%", 0, 0),
        (19, "GOS", "0%", 0, 0),
        (19, "Probiotica", "0%", 0, 0),

        # HiPP Bio Combiotik 2 (20)
        (20, "Magere melk", "0%", 0, 1),
        (20, "Weipoeder", "0%", 0, 1),
        (20, "Lactose", "0%", 0, 1),
        (20, "Palmolie", "0%", 0, 0),
        (20, "GOS", "0%", 0, 0),

        # HiPP Bio Combiotik 3 (21)
        (21, "Melkbestanddelen", "0%", 0, 1),
        (21, "Lactose", "0%", 0, 1),
        (21, "Palmolie", "0%", 0, 0),

        # HiPP HA Combiotik 1 (22)
        (22, "Gehydrolyseerd wei-eiwit", "0%", 0, 1),
        (22, "Lactose", "0%", 0, 1),
        (22, "GOS", "0%", 0, 0),

        # HiPP Anti-Reflux (23)
        (23, "Melkbestanddelen", "0%", 0, 1),
        (23, "Johannesbroodpitmeel", "0%", 0, 0),

        # Babybio Primea 1 (24)
        (24, "Magere melk", "0%", 0, 1),
        (24, "Weipoeder", "0%", 0, 1),
        (24, "Maïsmaltodextrine", "0%", 0, 0),
        (24, "Zonnebloemolie", "0%", 0, 0),

        # Babybio Primea 2 (25)
        (25, "Magere melk", "0%", 0, 1),
        (25, "Weipoeder", "0%", 0, 1),
        (25, "Maltodextrine", "0%", 0, 0),

        # Babybio Primea 3 (26)
        (26, "Melkbestanddelen", "0%", 0, 1),
        (26, "Lactose", "0%", 0, 1),

        # Babybio Optima 1 (27)
        (27, "Biologische melk", "0%", 0, 1),
        (27, "Weipoeder", "0%", 0, 1),

        # Babybio Caprea 1 (28)
        (28, "Volle geitenmelk", "0%", 0, 1),
        (28, "Lactose", "0%", 0, 1),

        # Olvarit Wortel (29)
        (29, "Wortel", "90%", 0, 0),
        (29, "Water", "10%", 0, 0),

        # Olvarit Wortel Aardappel Kip (30)
        (30, "Wortel", "40%", 0, 0),
        (30, "Aardappel", "30%", 0, 0),
        (30, "Kip", "20%", 0, 0),
        (30, "Zonnebloemolie", "5%", 0, 0),

        # Olvarit Appel Banaan (31)
        (31, "Appel", "60%", 0, 0),
        (31, "Banaan", "35%", 0, 0),

        # Olvarit Spaghetti Bolognese (32)
        (32, "Tomaat", "35%", 0, 0),
        (32, "Pasta (tarwe)", "25%", 0, 1),
        (32, "Rundvlees", "20%", 0, 0),

        # Olvarit Lasagne Groenten Rundvlees (33)
        (33, "Lasagnepasta", "25%", 0, 1),
        (33, "Rundvlees", "20%", 0, 0),
        (33, "Melkbestanddelen", "10%", 0, 1),

        # Bambix Fijne Granen Natuur (34)
        (34, "Tarwe", "50%", 0, 1),
        (34, "Maïs", "25%", 0, 0),
        (34, "Rijst", "20%", 0, 0),

        # Bambix Pap 8 Granen (35)
        (35, "Tarwe", "20%", 0, 1),
        (35, "Haver", "20%", 0, 1),
        (35, "Rogge", "15%", 0, 1),
        (35, "Gerst", "15%", 0, 1),
        (35, "Spelt", "10%", 0, 1),

        # Bambix Goede Nacht Pap Biscuit (36)
        (36, "Tarwe", "40%", 0, 1),
        (36, "Melkbestanddelen", "20%", 0, 1),
        (36, "Biscuit", "20%", 0, 1),

        # Bambix Ontbijtpap Volkoren (37)
        (37, "Volkoren tarwe", "50%", 0, 1),
        (37, "Haver", "25%", 0, 1),
        (37, "Maïs", "15%", 0, 0),

        # Bambix My First Muesli (38)
        (38, "Haver", "40%", 0, 1),
        (38, "Tarwe", "25%", 0, 1),
        (38, "Gedroogd fruit", "20%", 0, 0),

        # 39 Banana Baby Brekkie
        (39, "Haver", "55%", 0, 1),
        (39, "Banaan", "35%", 0, 0),

        # 40 Strawberry Baby Brekkie
        (40, "Haver", "50%", 0, 1),
        (40, "Aardbei", "25%", 0, 0),
        (40, "Banaan", "20%", 0, 0),

        # 41 Carrot Melty Sticks
        (41, "Maïsmeel", "60%", 0, 0),
        (41, "Wortel", "20%", 0, 0),
        (41, "Zonnebloemolie", "8%", 0, 0),

        # 42 Sweetcorn Melty Puffs
        (42, "Maïsmeel", "70%", 0, 0),
        (42, "Zoete maïs", "15%", 0, 0),
        (42, "Zonnebloemolie", "8%", 0, 0),

        # 43 Tomato Melty Puffs
        (43, "Maïsmeel", "65%", 0, 0),
        (43, "Tomaat", "15%", 0, 0),
        (43, "Zonnebloemolie", "8%", 0, 0),

        # 44 Mangoes Mangoes Mangoes
        (44, "Mango", "99%", 0, 0),
        (44, "Citroensap", "1%", 0, 0),

        # 45 Apples Apples Apples
        (45, "Appel", "99%", 0, 0),
        (45, "Citroensap", "1%", 0, 0),

        # 46 Pears Pears Pears
        (46, "Peer", "99%", 0, 0),
        (46, "Citroensap", "1%", 0, 0),

        # 47 Bananas Bananas Bananas
        (47, "Banaan", "99%", 0, 0),
        (47, "Citroensap", "1%", 0, 0),

        # 48 The Purple One Smoothie
        (48, "Banaan", "40%", 0, 0),
        (48, "Appel", "30%", 0, 0),
        (48, "Bosbes", "20%", 0, 0),
        (48, "Zwarte bes", "5%", 0, 0),

    ])

    for ing in ingredienten_data:
        cursor.execute(
            "INSERT INTO ingredienten (snack_id, ingredient_naam, hoeveelheid, is_additief, is_allergeen) VALUES (?,?,?,?,?)",
            ing
        )

    voeding_data = [
        (1, 285, 45, 1.5, 0.3, 4.2, 1.2, 0.05),
        (2, 420, 5, 12, 2.1, 6.8, 8.2, 0.3),
        (3, 390, 2, 8, 1.2, 5.5, 6.8, 0.2),
        (4, 320, 38, 2.1, 0.8, 2.9, 1.8, 0.15),
        (5, 370, 18, 5.5, 1.2, 7.8, 12, 0.25),
        (6, 410, 22, 8.5, 3.2, 3.1, 8.8, 0.45),
        (7, 310, 42, 3.2, 0.5, 6.1, 2.8, 0.02),
        (8, 380, 3, 6.5, 1.1, 4.8, 7.2, 0.18),
        (9, 510, 54, 27, 9.0, 0.0, 11.0, 1.8),
        (10, 505, 53, 26, 8.8, 0.0, 11.5, 1.9),
        (11, 495, 50, 24, 8.0, 0.0, 12.0, 1.8),
        (12, 500, 52, 26, 8.5, 0.0, 11.0, 1.9),
        (13, 500, 52, 26, 8.5, 0.0, 11.0, 1.9),

        # NAN
        (14, 510, 55, 27, 9.0, 0.0, 10.5, 1.8),
        (15, 505, 54, 26, 8.8, 0.0, 11.0, 1.9),
        (16, 495, 50, 24, 8.0, 0.0, 12.0, 1.8),
        (17, 510, 55, 27, 9.0, 0.0, 11.0, 1.8),
        (18, 500, 52, 26, 8.5, 0.0, 11.0, 1.9),

        # HiPP
        (19, 505, 53, 26, 8.5, 0.3, 10.5, 1.7),
        (20, 500, 52, 25, 8.3, 0.3, 11.0, 1.8),
        (21, 490, 48, 24, 8.0, 0.3, 12.0, 1.7),
        (22, 500, 52, 26, 8.5, 0.3, 11.0, 1.8),
        (23, 495, 50, 25, 8.2, 0.5, 11.0, 1.8),

        # Babybio
        (24, 500, 52, 26, 8.5, 0.2, 10.5, 1.7),
        (25, 495, 51, 25, 8.3, 0.2, 11.0, 1.8),
        (26, 490, 48, 24, 8.0, 0.2, 12.0, 1.7),
        (27, 500, 52, 26, 8.5, 0.2, 10.5, 1.7),
        (28, 505, 50, 28, 9.5, 0.0, 11.0, 1.8),

        # Olvarit
        (29, 35, 4.5, 0.2, 0.0, 2.5, 0.8, 0.02),
        (30, 70, 2.5, 2.0, 0.3, 2.0, 3.5, 0.05),
        (31, 55, 11.0, 0.2, 0.0, 1.8, 0.5, 0.01),
        (32, 85, 3.5, 2.5, 0.6, 2.2, 4.0, 0.10),
        (33, 95, 3.0, 3.0, 1.0, 2.0, 4.5, 0.15),

        # Bambix
        (34, 385, 8.0, 3.0, 0.5, 6.0, 11.0, 0.10),
        (35, 390, 7.0, 3.5, 0.6, 7.0, 12.0, 0.10),
        (36, 400, 12.0, 4.0, 1.2, 5.0, 10.0, 0.20),
        (37, 380, 6.0, 3.0, 0.5, 8.0, 11.0, 0.10),
        (38, 370, 10.0, 4.0, 0.6, 8.5, 9.0, 0.05),

        (39, 375, 18, 5.5, 1.0, 7.5, 11.0, 0.20),
        (40, 370, 16, 5.0, 1.0, 7.0, 10.5, 0.20),

        (41, 390, 2.0, 8.0, 1.2, 5.5, 6.5, 0.15),
        (42, 385, 2.5, 7.5, 1.1, 5.0, 6.0, 0.15),
        (43, 390, 3.0, 8.0, 1.2, 5.0, 6.0, 0.18),

        (44, 65, 13.0, 0.3, 0.0, 1.5, 0.7, 0.01),
        (45, 55, 11.0, 0.2, 0.0, 2.2, 0.4, 0.01),
        (46, 57, 10.0, 0.2, 0.0, 3.0, 0.4, 0.01),
        (47, 89, 12.0, 0.3, 0.1, 2.6, 1.0, 0.01),

        (48, 62, 11.5, 0.3, 0.0, 2.0, 0.5, 0.01),

    ]

    for v in voeding_data:
        cursor.execute(
            "INSERT INTO voedingswaarden (snack_id, calorieën, suiker, vet, verzadigd_vet, vezels, eiwitten, zout) VALUES (?,?,?,?,?,?,?,?)",
            v
        )

    winkels_data = [
        ("Colruyt", "https://www.colruyt.be"),
        ("Delhaize", "https://www.delhaize.be"),
        ("Carrefour", "https://www.carrefour.be"),
        ("Lidl", "https://www.lidl.be"),
        ("Bol.com", "https://www.bol.com"),
    ]
    for w in winkels_data:
        cursor.execute("INSERT INTO winkels (naam, website) VALUES (?,?)", w)

    import random
    for snack_id in range(1, 9):
        for winkel_id in range(1, 6):
            if random.random() > 0.3:
                prijs = round(random.uniform(1.49, 5.99), 2)
                cursor.execute(
                    "INSERT INTO snack_prijzen (snack_id, winkel_id, prijs) VALUES (?,?,?)",
                    (snack_id, winkel_id, prijs)
                )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_database()
    seed_demo_data()
    print("Database aangemaakt en gevuld met demo data.")
