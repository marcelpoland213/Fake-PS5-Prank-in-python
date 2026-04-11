import pygame
import cv2
import sys
import os
from datetime import datetime

# --- KONFIGURACJA ---
INTRO_VIDEO = "assets/intro.mp4"
INTRO_AUDIO = "assets/intro.mp3"
LOOP_VIDEO = "assets/loop.mp4"
LOOP_AUDIO = "assets/loop.mp3"

def draw_ui(screen):
    now = datetime.now().strftime("%H:%M")
    white = (220, 220, 220)
    try:
        font_main = pygame.font.SysFont("Segoe UI Light", 35)
        font_clock = pygame.font.SysFont("Segoe UI", 28)
    except:
        font_main = pygame.font.SysFont("Arial", 32)
        font_clock = pygame.font.SysFont("Arial", 26)

    time_surf = font_clock.render(now, True, white)
    screen.blit(time_surf, (screen.get_width() - 130, 50))

    line1 = font_main.render("This PlayStation 5 has occurred an error while updating..", True, white)
    line2 = font_main.render("Please insert your USB Flash Drive with a PS5 image on it.", True, white)
    
    rect1 = line1.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 - 30))
    rect2 = line2.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 35))
    
    screen.blit(line1, rect1)
    screen.blit(line2, rect2)

def play_video(video_path, audio_path, screen, clock, loop=False):
    cap = cv2.VideoCapture(video_path)
    
    # Przyspieszamy odczyt poprzez ustawienie bufora
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)

    if os.path.exists(audio_path):
        try:
            pygame.mixer.music.load(audio_path)
            pygame.mixer.music.play(-1 if loop else 0)
        except:
            pass

    sw, sh = screen.get_size()
    
    # Licznik klatek do optymalizacji (wyświetlamy co drugą, jeśli trzeba)
    frame_count = 0

    while True:
        ret, frame = cap.read()
        
        if not ret:
            if loop:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            else:
                break

        frame_count += 1
        # OPTYMALIZACJA 1: Jeśli plik jest gigantyczny, pomijamy co drugą klatkę, 
        # co drastycznie zmniejsza zużycie procesora o 50%
        if frame_count % 2 != 0:
            continue

        # OPTYMALIZACJA 2: Szybka konwersja kolorów
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # OPTYMALIZACJA 3: Najszybsza możliwa rotacja i skalowanie
        # Jeśli film ma inną orientację, lepiej go obrócić raz w edytorze wideo.
        # Tutaj używamy najprostszej metody przesyłu do Pygame.
        frame = cv2.transpose(frame)
        surf = pygame.surfarray.make_surface(frame)
        
        # Używamy transform.scale zamiast smoothscale (scale jest 10x szybsze)
        if surf.get_rect().size != (sw, sh):
            surf = pygame.transform.scale(surf, (sw, sh))
        
        screen.blit(surf, (0, 0))
        
        if loop:
            draw_ui(screen)

        pygame.display.flip()
        
        # Czyścimy kolejkę zdarzeń bez sprawdzania klawiszy
        pygame.event.pump()

    cap.release()
    pygame.mixer.music.stop()

def main():
    # Wyłączamy zbędne podsystemy Pygame dla szybkości
    pygame.display.init()
    pygame.font.init()
    pygame.mixer.init()
    
    # Tryb Fullscreen z optymalizacją sprzętową (HWSURFACE + DOUBLEBUF)
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF)
    pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()

    if os.path.exists(INTRO_VIDEO):
        play_video(INTRO_VIDEO, INTRO_AUDIO, screen, clock, loop=False)
    
    play_video(LOOP_VIDEO, LOOP_AUDIO, screen, clock, loop=True)

if __name__ == "__main__":
    main()
