# ============================================================
# constants.py — Toutes les constantes globales du jeu
# ============================================================

# Fenêtre
SCREEN_W = 1024
SCREEN_H = 768
TITLE = "Urban Chaos — Open World"
FPS = 60

# Monde (taille de la carte en pixels)
WORLD_W = 3200
WORLD_H = 3200
TILE_SIZE = 64

# Couleurs (palette personnalisée)
C_SKY        = (180, 210, 170)   # Fond herbe/terre
C_ROAD       = (70,  70,  80)    # Routes
C_ROAD_LINE  = (230, 200, 50)    # Lignes de route
C_SIDEWALK   = (190, 180, 160)   # Trottoirs
C_BUILDING_A = (160, 130, 100)   # Bâtiment type A
C_BUILDING_B = (120, 100, 140)   # Bâtiment type B
C_BUILDING_C = (100, 130, 120)   # Bâtiment type C
C_BUILDING_WIN = (220, 240, 255) # Fenêtres
C_PARK       = (80,  160,  80)   # Parcs
C_WATER      = (80,  140, 200)   # Eau
C_WHITE      = (255, 255, 255)
C_BLACK      = (0,   0,   0)
C_RED        = (220,  50,  50)
C_BLUE       = (50,   80, 220)
C_YELLOW     = (230, 200,  50)
C_GREEN      = (60,  180,  60)
C_ORANGE     = (230, 130,  40)
C_GREY       = (150, 150, 150)
C_DARK_GREY  = (60,   60,  70)
C_POLICE     = (30,   60, 200)

# Joueur
PLAYER_SPEED_WALK = 2.5
PLAYER_SPEED_RUN  = 5.0
PLAYER_SIZE       = 12

# Véhicule
VEHICLE_MAX_SPEED    = 7.0
VEHICLE_ACCEL        = 0.25
VEHICLE_BRAKE        = 0.35
VEHICLE_FRICTION     = 0.05
VEHICLE_TURN_SPEED   = 3.0   # degrés par frame
VEHICLE_WIDTH        = 28
VEHICLE_HEIGHT       = 48

# IA Piétons
PEDESTRIAN_SPEED     = 1.0
PEDESTRIAN_SIZE      = 10
NUM_PEDESTRIANS      = 30

# IA Voitures
AI_CAR_SPEED         = 3.0
NUM_AI_CARS          = 12

# Police
POLICE_SPEED_WALK    = 2.8
POLICE_SPEED_CHASE   = 5.5
POLICE_SIZE          = 12
WANTED_DECAY         = 0.002   # Baisse du wanted par frame
WANTED_MAX           = 5       # Niveau max étoiles

# Missions
MISSION_RADIUS       = 40      # Rayon pour valider arrivée

# HUD
HUD_H = 80
