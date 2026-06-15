"""
Hill Climb Racing 
Steuerung: Q = Gas, E = Bremse
"""
import pygame              # Pygame-Bibliothek für das gesamte Spiel
import sys                 # Systembefehle für sauberes Beenden
from game import Game      # Haupt-Spielklasse importieren

def main():                # Hauptfunktion – Einstiegspunkt des Spiels
    pygame.init()          # Pygame komplett initialisieren (Display, Events, etc.)
    pygame.mixer.init()    # Sound-Mixer initialisieren (für spätere Sounds)

    screen = pygame.display.set_mode((1200, 600))  # Spielfenster mit 1200x600 Pixeln erstellen
    pygame.display.set_caption("Hill Climb Racer") # Fenstertitel setzen
    clock = pygame.time.Clock()                     # Clock-Objekt für FPS-Begrenzung

    game = Game(screen)    # Spielinstanz erstellen und Screen übergeben

    while True:            # Haupt-Spielschleife – läuft bis das Spiel beendet wird
        dt = clock.tick(60) / 1000.0  # Auf 60 FPS begrenzen, Delta-Time in Sekunden berechnen

        for event in pygame.event.get():        # Alle Pygame-Events der aktuellen Frame verarbeiten
            if event.type == pygame.QUIT:       # Fenster-Schließen-Button geklickt
                pygame.quit()                   # Pygame sauber beenden
                sys.exit()                      # Programm beenden
            game.handle_event(event)            # Event an die Spielklasse weitergeben

        game.update(dt)    # Spiellogik für diesen Frame berechnen (Physik, Kollisionen etc.)
        game.draw()        # Alles auf den Screen zeichnen
        pygame.display.flip()  # Fertigen Frame auf den Bildschirm ausgeben (Double-Buffering)

if __name__ == "__main__": # Nur ausführen wenn direkt gestartet (nicht wenn importiert)
    main()                 # Hauptfunktion aufrufen